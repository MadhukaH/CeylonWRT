#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# CeylonWRT - tests for scripts/router-acceptance-check.sh, the read-only router report.
# Everything runs against a fake root directory with stub commands. No router is contacted.
set -euo pipefail
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
# ROUTER_CHECK_SCRIPT lets a maintainer run these tests against a modified copy of the report.
check="${ROUTER_CHECK_SCRIPT:-$root/scripts/router-acceptance-check.sh}"
tmp="$(mktemp -d)"
tmp="$(cd "$tmp" && pwd -P)"
trap 'rm -rf -- "$tmp"' EXIT
bin="$tmp/bin"
real="$tmp/real"
data="$tmp/data"
fake="$tmp/fake"
scenario="static analysis"

die() {
    echo "Router check test failed [$scenario]: $*" >&2
    exit 1
}

[ -f "$check" ] || die "scripts/router-acceptance-check.sh is missing"
sh -n "$check" || die "POSIX sh syntax error"
bb_bin=""
if bb_bin="$(command -v busybox)"; then
    "$bb_bin" sh -n "$check" || die "BusyBox ash syntax error"
else
    echo "BusyBox is not installed: the ash checks are skipped." >&2
fi

# --------------------------------------------------------------------------------------------
# 1. Static guarantees: the script text must not contain anything that changes a router.
# --------------------------------------------------------------------------------------------
# Splits text into words; options such as -ln and numbers are not words.
words() { tr -cs 'A-Za-z0-9_.+-' '\n' | grep -E '^[A-Za-z_]' || true; }

static_violations() { # <script>: prints one line for every way the script could change something
    local f="$1" code rest form cmd wordlist
    code="$(grep -Ev '^[[:space:]]*(#|$)' "$f")"

    # Words that name commands which change files, services, the modem or the system.
    words <<<"$code" | sort -u | grep -xE 'rm|mv|cp|ln|touch|chmod|chown|chgrp|mkdir|mknod|truncate|install|reboot|poweroff|halt|shutdown|firstboot|sysupgrade|mtd|dd|opkg|apk|ifup|ifdown|ifconfig|logger|kill|killall|pkill|tee|sms_tool|setbands|wifi|passwd|sync|mount|umount|crontab|eval|exec|getline|swconfig' | sed 's/^/forbidden word: /' || true
    grep -nE '(^|[^A-Za-z0-9_.])system[[:space:]]*\(' <<<"$code" | sed 's/^/system() call: /' || true
    grep -nE 'sed[[:space:]]+-[A-Za-z]*i' <<<"$code" | sed 's/^/in-place sed: /' || true
    grep -n 'init\.d' <<<"$code" | sed 's/^/init script use: /' || true

    # Commands that may only appear in one read-only form. Remove the allowed forms, then the
    # fixed report messages, and no other use of these commands may remain.
    rest="$code"
    while IFS= read -r form; do
        rest="${rest//"$form"/}"
    done <<'FORMS'
uci -q get
uci -q show wireless
have uci
have nft
ubus call system board
uname -r
date '+%Y-%m-%d %H:%M:%S %z'
ifstatus LTE_4
ifstatus LTE
ip -4 route show default
ping -c 1 -W 3 1.1.1.1
nslookup openwrt.org
readlink -f
ps w
netstat -ln
nft -nn list chain inet fw4 input_wan
find "$R/overlay/upper" -type f
logread 2>/dev/null
FORMS
    rest="$(sed -E 's/(pass|fail|warn|info|vol|say|section)[[:space:]]+"[^"$]*"//g' <<<"$rest")"
    wordlist="$(words <<<"$rest")"
    for cmd in uci ubus ip nft ps netstat logread date ifstatus readlink ping nslookup find uname; do
        if grep -qx "$cmd" <<<"$wordlist"; then
            echo "command used in a form that is not on the read-only list: $cmd"
        fi
    done

    # Only the two project files may be sourced.
    grep -nE '^[[:space:]]*\.[[:space:]]' <<<"$code" | grep -vE '\. "\$(lib|handler)"$' | sed 's/^/unexpected sourced file: /' || true

    # No output may be written anywhere except /dev/null.
    sed -E 's/[0-9]*>[[:space:]]*\/dev\/null//g; s/[0-9]*>&[0-9]//g' <<<"$code" | grep -n '>' | sed 's/^/output redirection: /' || true

    # Only read-only modem queries may be named in the script.
    grep -oE 'AT\+[A-Za-z0-9]+[=?]?[0-9,]*' <<<"$code" | sort -u | grep -vxE 'AT\+(CFUN\?|CEREG\?|CSQ)' | sed 's/^/AT command not on the read-only list: /' || true
}

found="$(static_violations "$check")"
[ -z "$found" ] || die "the script is not read-only:"$'\n'"$found"

# The detector itself must catch every kind of change, or the check above proves nothing.
mutants=(
    'uci set system.@system[0].hostname=x'
    'uci -q commit'
    'uci -q batch'
    'rm -f /tmp/x'
    'echo x > /tmp/x'
    'printf y >> /tmp/x'
    'sms_tool -d /dev/ttyUSB5 at AT+CFUN=0'
    "lt72a_at \"\$port\" 'AT+CFUN=1' OK"
    "lt72a_at \"\$port\" 'AT+SPLBAND=1,0,128,0,132,0' OK"
    'reboot'
    'nft add rule inet fw4 input accept'
    'ubus call network reload'
    'sed -i s/a/b/ /etc/x'
    'date -s 2020-01-01'
    '/etc/init.d/network restart'
    'find /tmp -delete'
    'ip route add default dev x'
    'logread -f'
    'ifstatus -x LTE'
    'ifstatus -x LTE_4'
    'eval "$x"'
    '. /tmp/other.sh'
    'ps -o pid'
    'netstat -p'
)
for mutant in "${mutants[@]}"; do
    scenario="mutant: $mutant"
    { cat "$check"; printf '%s\n' "$mutant"; } > "$tmp/mutant.sh"
    [ -n "$(static_violations "$tmp/mutant.sh")" ] || die "the static check did not notice the change"
done

# --------------------------------------------------------------------------------------------
# 2. Behaviour: run the report against a fake root and stub commands.
# --------------------------------------------------------------------------------------------
sh_bin="$(command -v dash || command -v sh)"
real_readlink="$(command -v readlink)" || die "the test needs readlink"
# Git Bash otherwise copies the tools away from their DLLs and copies the modem link
# as a regular file. Keep the isolated PATH and use MSYS symlinks for the fixtures.
if [[ "$OSTYPE" == msys* ]]; then
    export MSYS="${MSYS:+$MSYS }winsymlinks:sys"
fi
mkdir -p "$bin" "$real"
for tool in awk basename cat cut date find grep head ls mkdir sed tail timeout tr uname wc; do
    src="$(command -v "$tool")" || die "the test needs the $tool command"
    ln -s "$src" "$real/$tool"
done

stub() { # <name>: the script is read from stdin
    cat > "$bin/$1"
    chmod +x "$bin/$1"
}

# Git Bash mounts NTFS with noacl. Simulate only the fixture key's POSIX mode there.
if [[ "$OSTYPE" == msys* ]]; then
    stub ls <<'EOF'
#!/bin/sh
if [ "$*" = "-l $FAKE_ROOT/etc/uhttpd.key" ]; then
    printf '%s\n' "${FAKE_KEY_MODE:--rw-------}"
else
    exec "$REAL_LS" "$@"
fi
EOF
fi

stub uci <<'EOF'
#!/bin/sh
# Read-only fake of uci over a key=value file; any other verb is recorded as a violation.
echo "uci $*" >> "$TEST_DATA/calls"
[ "${1:-}" = "-q" ] && shift
case "${1:-}" in
    get) awk -v k="${2:-}" 'index($0, k "=") == 1 { print substr($0, length(k) + 2); f = 1; exit } END { exit !f }' "$TEST_DATA/uci.db" ;;
    show) awk -v p="${2:-}." 'index($0, p) == 1' "$TEST_DATA/uci.db" ;;
    *) echo "uci $*" >> "$TEST_DATA/violations"; exit 99 ;;
esac
EOF
stub ubus <<'EOF'
#!/bin/sh
[ "$*" = "call system board" ] || { echo "ubus $*" >> "$TEST_DATA/violations"; exit 99; }
cat "$TEST_DATA/board.json"
EOF
stub ifstatus <<'EOF'
#!/bin/sh
# Only the two read-only status queries exist: LTE and its DHCP child LTE_4 (protocol ncm).
case "$*" in
    LTE) f="$TEST_DATA/ifstatus.json" ;;
    LTE_4) f="$TEST_DATA/ifstatus-LTE_4.json" ;;
    *) echo "ifstatus $*" >> "$TEST_DATA/violations"; exit 99 ;;
esac
cat "$f" 2>/dev/null || exit 1
EOF
stub ip <<'EOF'
#!/bin/sh
[ "$*" = "-4 route show default" ] || { echo "ip $*" >> "$TEST_DATA/violations"; exit 99; }
cat "$TEST_DATA/route.txt" 2>/dev/null || exit 1
EOF
stub ps <<'EOF'
#!/bin/sh
[ "$*" = "w" ] || { echo "ps $*" >> "$TEST_DATA/violations"; exit 99; }
cat "$TEST_DATA/ps.txt" 2>/dev/null || exit 1
EOF
stub netstat <<'EOF'
#!/bin/sh
[ "$*" = "-ln" ] || { echo "netstat $*" >> "$TEST_DATA/violations"; exit 99; }
cat "$TEST_DATA/netstat.txt" 2>/dev/null || exit 1
EOF
stub nft <<'EOF'
#!/bin/sh
[ "$*" = "-nn list chain inet fw4 input_wan" ] || { echo "nft $*" >> "$TEST_DATA/violations"; exit 99; }
cat "$TEST_DATA/nft.txt" 2>/dev/null || exit 1
EOF
stub logread <<'EOF'
#!/bin/sh
[ "$#" -eq 0 ] || { echo "logread $*" >> "$TEST_DATA/violations"; exit 99; }
cat "$TEST_DATA/logread.txt" 2>/dev/null || exit 1
EOF
stub ping <<'EOF'
#!/bin/sh
echo "ping $*" >> "$TEST_DATA/calls"
[ "$*" = "-c 1 -W 3 1.1.1.1" ] || { echo "ping $*" >> "$TEST_DATA/violations"; exit 99; }
exit "${FAKE_PING_RC:-0}"
EOF
stub nslookup <<'EOF'
#!/bin/sh
echo "nslookup $*" >> "$TEST_DATA/calls"
[ "$*" = "openwrt.org" ] || { echo "nslookup $*" >> "$TEST_DATA/violations"; exit 99; }
exit "${FAKE_DNS_RC:-0}"
EOF
stub flock <<'EOF'
#!/bin/sh
# flock -x|-n LOCKFILE command...: record the use, then run the command without locking
echo "flock $1 ${2##*/}" >> "$TEST_DATA/calls"
shift 2
exec "$@"
EOF
stub sleep <<'EOF'
#!/bin/sh
exit 0
EOF
stub readlink <<'EOF'
#!/bin/sh
# readlink -f: absolute router paths below /dev are looked up inside the fake root
[ "${1:-}" = "-f" ] || exit 1
p="${2:-}"
case "$p" in /dev/*) p="$FAKE_ROOT$p" ;; esac
exec "$REAL_READLINK" -f "$p"
EOF
stub sms_tool <<'EOF'
#!/bin/sh
# sms_tool -d PORT at COMMAND: answers like the modem and adds identifiers that must never be shown
[ "${1:-}" = "-d" ] && [ "${3:-}" = "at" ] || { echo "sms_tool $*" >> "$TEST_DATA/violations"; exit 98; }
echo "$4" >> "$TEST_DATA/at-log"
printf '+CGSN: 861234567890123\r\n+ICCID: 89940000000000000000\r\n'
case "$4" in
    'AT+CFUN?') printf '+CFUN: %s\r\n\r\nOK\r\n' "${FAKE_CFUN:-1}" ;;
    'AT+CEREG?') printf '+CEREG: 2,%s,"1A2B","0C3D4E5F",%s\r\n\r\nOK\r\n' "${FAKE_CEREG:-1}" "${FAKE_ACT-7}" ;;
    'AT+CSQ') printf '+CSQ: %s,99\r\n\r\nOK\r\n' "${FAKE_CSQ:-21}" ;;
    'AT+SPLBAND=0') printf '+SPLBAND: %s\r\n\r\nOK\r\n' "${FAKE_SPLBAND:-0,128,0,132,0}" ;;
    *) echo "sms_tool $*" >> "$TEST_DATA/violations"; exit 97 ;;
esac
EOF

# Values that must never appear in a report.
cat > "$tmp/secrets.txt" <<'EOF'
0a1b2c3d-4e5f-4a6b-8c7d-9e0f1a2b3c4d
FAKEHASHVALUE
FAKEAUTHKEYDATA
100.64.12.34
100.64.12.33
861234567890123
89940000000000000000
0C3D4E5F
EOF

build_fixture() {
    rm -rf -- "$fake" "$data"
    mkdir -p "$data" "$fake"/{tmp/sysinfo,etc/rc.d,etc/dropbear,proc,overlay/upper/etc/config,dev,var/lock,usr/lib,usr/share/modemband}
    mkdir -p "$fake/sys/class/leds/green:lan" "$fake/sys/class/leds/green:wifi"
    printf '%s\n' 'tozed,zlt-s12-pro' > "$fake/tmp/sysinfo/board_name"
    printf '%s\n' "DISTRIB_ID='OpenWrt'" "DISTRIB_RELEASE='25.12.6'" "DISTRIB_REVISION='r00000-0000000000'" > "$fake/etc/openwrt_release"
    printf '%s\n' 'TECHDISK_NAME="CeylonWRT"' 'TECHDISK_VERSION="1.0.0-rc14"' > "$fake/etc/techdisk-release"
    echo '1234.56 7890.12' > "$fake/proc/uptime"
    printf '%s\n' 'root:FAKEHASHVALUE:19000:0:99999:7:::' 'daemon:*:0:0:99999:7:::' > "$fake/etc/shadow"
    echo fake-certificate > "$fake/etc/uhttpd.crt"
    echo fake-material > "$fake/etc/uhttpd.key"
    chmod 600 "$fake/etc/uhttpd.key"
    for sv in S92modemband-restore S93modem-watchdog S94modem-leds S97wifi-led; do : > "$fake/etc/rc.d/$sv"; done
    for bf in etc/uci-defaults/99-techdisk-defaults etc/techdisk-release usr/lib/lt72a-modem.sh \
        usr/share/modemband/17824055 usr/sbin/modemband-restore usr/sbin/modem-watchdog \
        usr/sbin/modem-leds-monitor usr/sbin/wifi-led-monitor www/luci-static/techdisk/favicon.svg; do
        mkdir -p "$fake/rom/$(dirname "$bf")"
        : > "$fake/rom/$bf"
    done
    : > "$fake/overlay/upper/etc/config/system"
    : > "$fake/overlay/upper/etc/config/network"

    # USB 1782:4055 with the NCM control port (:1.8) and two AT ports, like the real modem.
    usb="$fake/sys/bus/usb/devices/1-1"
    mkdir -p "$usb"
    echo 1782 > "$usb/idVendor"
    echo 4055 > "$usb/idProduct"
    for pair in 1.8:ttyUSB3 1.11:ttyUSB5 1.13:ttyUSB6; do
        mkdir -p "$usb/1-1:${pair%%:*}/${pair##*:}"
        : > "$fake/dev/${pair##*:}"
    done
    ln -s "$fake/dev/ttyUSB3" "$fake/dev/lt72a-ncm"

    # The real helper library and band handler, pointed at the fake root ("-c" becomes "-e").
    sed -e 's|/dev/null|@@NULL@@|g' \
        -e "s|/sys/bus/usb/devices|$fake/sys/bus/usb/devices|g" \
        -e "s|/var/lock|$fake/var/lock|g" \
        -e "s|/dev/|$fake/dev/|g" \
        -e 's|@@NULL@@|/dev/null|g' \
        -e 's|\[ -c "\$\([a-z_]*\)" \]|[ -e "$\1" ]|g' \
        "$root/files/usr/lib/lt72a-modem.sh" > "$fake/usr/lib/lt72a-modem.sh"
    sed -e "s|^\. /usr/lib/lt72a-modem.sh|. $fake/usr/lib/lt72a-modem.sh|" \
        -e 's|\[ -c "\$\([a-z_]*\)" \]|[ -e "$\1" ]|g' \
        "$root/files/usr/share/modemband/17824055" > "$fake/usr/share/modemband/17824055"
    grep -q "$fake/dev/" "$fake/usr/lib/lt72a-modem.sh" \
        && grep -q "$fake/sys/bus/usb/devices" "$fake/usr/lib/lt72a-modem.sh" \
        && grep -q "$fake/var/lock" "$fake/usr/lib/lt72a-modem.sh" \
        && ! grep -q '\[ -c ' "$fake/usr/lib/lt72a-modem.sh" "$fake/usr/share/modemband/17824055" \
        && grep -q "^\. $fake/usr/lib/lt72a-modem.sh" "$fake/usr/share/modemband/17824055" \
        || die "the fake-root rewrite of the modem library did not apply"

    cat > "$data/uci.db" <<'EOF'
techdisk.meta.initialized=1
system.@system[0].hostname=CeylonWRT
system.@system[0].zonename=Asia/Colombo
network.lan.ipaddr=192.168.2.1
network.lan.netmask=255.255.255.0
network.LTE.proto=ncm
network.LTE.device=/dev/lt72a-ncm
network.LTE.pdptype=ipv4
network.LTE.metric=2
network.LTE.auto=1
dhcp.lan.start=100
dhcp.lan.limit=150
uhttpd.main.redirect_https=1
uhttpd.main.rfc1918_filter=1
dropbear.@dropbear[0].Interface=lan
ttyd.@ttyd[0].interface=@lan
ttyd.@ttyd[0].enabled=1
luci_statistics.collectd_rrdtool.DataDir=/tmp/rrd
luci.main.mediaurlbase=/luci-static/argon
modemband.@modemband[0].saved_bands=3 8 40
firewall.@zone[0]=zone
firewall.@zone[0].name=lan
firewall.@zone[0].input=ACCEPT
firewall.@zone[1]=zone
firewall.@zone[1].name=wan
firewall.@zone[1].network=LTE
firewall.@zone[1].input=REJECT
firewall.@zone[1].masq=1
wireless.radio0=wifi-device
wireless.radio0.band=2g
wireless.radio0.country=LK
wireless.radio1=wifi-device
wireless.radio1.band=5g
wireless.radio1.country=LK
wireless.default_radio0=wifi-iface
wireless.default_radio0.device=radio0
wireless.default_radio0.mode=ap
wireless.default_radio0.ssid=CeylonWRT_2.4G
wireless.default_radio0.encryption=psk2+ccmp
wireless.default_radio0.wps_pushbutton=0
wireless.default_radio0.key=0a1b2c3d-4e5f-4a6b-8c7d-9e0f1a2b3c4d
wireless.default_radio1=wifi-iface
wireless.default_radio1.device=radio1
wireless.default_radio1.mode=ap
wireless.default_radio1.ssid=CeylonWRT_5G
wireless.default_radio1.encryption=psk2+ccmp
wireless.default_radio1.wps_pushbutton=0
wireless.default_radio1.key=0a1b2c3d-4e5f-4a6b-8c7d-9e0f1a2b3c4d
EOF
    cat > "$data/board.json" <<'EOF'
{
	"kernel": "6.12.112",
	"hostname": "CeylonWRT",
	"model": "TOZED ZLT S12 PRO",
	"board_name": "tozed,zlt-s12-pro",
	"rootfs_type": "squashfs"
}
EOF
    # Like the real router: the ncm interface LTE holds no address, its DHCP child LTE_4 holds the lease.
    cat > "$data/ifstatus.json" <<'EOF'
{
	"up": true,
	"pending": false,
	"available": true,
	"autostart": true,
	"uptime": 1234,
	"l3_device": "wwan0",
	"proto": "ncm",
	"ipv4-address": [

	],
	"ipv6-address": [

	],
	"route": [

	]
}
EOF
    cat > "$data/ifstatus-LTE_4.json" <<'EOF'
{
	"up": true,
	"pending": false,
	"available": true,
	"autostart": true,
	"uptime": 1230,
	"l3_device": "wwan0",
	"proto": "dhcp",
	"ipv4-address": [
		{
			"address": "100.64.12.34",
			"mask": 30
		}
	],
	"ipv6-address": [

	],
	"route": [
		{
			"target": "0.0.0.0",
			"mask": 0,
			"nexthop": "100.64.12.33"
		}
	],
	"inactive": {"ipv4-address": [], "ipv6-address": []}
}
EOF
    echo 'default via 100.64.12.33 dev wwan0 proto static src 100.64.12.34 metric 2' > "$data/route.txt"
    cat > "$data/ps.txt" <<'EOF'
  PID USER       VSZ STAT COMMAND
    1 root      1604 S    /sbin/procd
  412 root       968 S    /usr/sbin/dropbear -F -P /var/run/dropbear.1.pid -p 192.168.2.1:22 -K 300 -T 3
  455 root      1164 S    /usr/sbin/uhttpd -f -h /www -r CeylonWRT -x /cgi-bin -u /ubus -t 60 -R -p 0.0.0.0:80 -s 0.0.0.0:443 -C /etc/uhttpd.crt -K /etc/uhttpd.key
  520 root      2240 S    /usr/bin/ttyd -p 7681 -i br-lan /bin/login
  601 root      3100 S    /usr/sbin/collectd -f -C /var/etc/collectd.conf
  633 root       900 S    {modem-leds-monitor} /bin/sh /usr/sbin/modem-leds-monitor
  640 root       900 S    {wifi-led-monitor} /bin/sh /usr/sbin/wifi-led-monitor
EOF
    cat > "$data/netstat.txt" <<'EOF'
Active Internet connections (only servers)
Proto Recv-Q Send-Q Local Address           Foreign Address         State
tcp        0      0 192.168.2.1:22          0.0.0.0:*               LISTEN
tcp        0      0 0.0.0.0:80              0.0.0.0:*               LISTEN
tcp        0      0 0.0.0.0:443             0.0.0.0:*               LISTEN
tcp        0      0 0.0.0.0:7681            0.0.0.0:*               LISTEN
tcp        0      0 :::80                   :::*                    LISTEN
tcp        0      0 :::443                  :::*                    LISTEN
udp        0      0 0.0.0.0:53              0.0.0.0:*
EOF
    cat > "$data/nft.txt" <<'EOF'
table inet fw4 {
	chain input_wan {
		meta nfproto ipv4 udp dport 68 counter packets 80 bytes 26240 accept comment "!fw4: Allow-DHCP-Renew"
		icmp type echo-request counter packets 22 bytes 1848 accept comment "!fw4: Allow-Ping"
		meta nfproto ipv4 meta l4proto igmp counter packets 443 bytes 0 accept comment "!fw4: Allow-IGMP"
		meta nfproto ipv6 udp dport 546 ct state new,untracked counter packets 7681 bytes 0 accept comment "!fw4: Allow-DHCPv6"
		jump reject_from_wan
	}
}
EOF
    cat > "$data/logread.txt" <<'EOF'
Fri Dec 18 10:00:01 2026 user.notice modemband-restore: Active LTE bands ('3 8 40') already match saved config; no action needed.
Fri Dec 18 10:00:04 2026 user.notice modem-watchdog: LTE SIM not yet registered (CEREG='+CEREG: 2,2,"1A2B","0C3D4E5F",7'); waiting 10s before interface check.
Fri Dec 18 10:00:04 2026 user.notice modem-watchdog: a SIM identifier 89940000000000000000 reached the log
Fri Dec 18 10:00:05 2026 user.notice modem-watchdog: LTE SIM registered (CEREG stat=1).
Fri Dec 18 10:00:06 2026 daemon.notice netifd: Interface 'LTE' is now up
Fri Dec 18 10:00:07 2026 daemon.info dnsmasq[1]: read /etc/hosts - 8 names
EOF
}

snapshot() { # everything the report must leave untouched
    (
        cd "$fake"
        find . | sort
        find . -type f -exec cksum {} + | sort
        find . -type l -printf '%p -> %l\n' | sort
        find . -printf '%p %m\n' | sort
    )
    cksum "$data/uci.db"
}

db_set() { # <key> <value>
    awk -v k="$1" 'index($0, k "=") != 1' "$data/uci.db" > "$data/uci.new"
    echo "$1=$2" >> "$data/uci.new"
    mv "$data/uci.new" "$data/uci.db"
}
db_del() { # <key>
    awk -v k="$1" 'index($0, k "=") != 1' "$data/uci.db" > "$data/uci.new"
    mv "$data/uci.new" "$data/uci.db"
}

rc=0
before=""
begin() { scenario="$1"; build_fixture; }
go() { # <sh|busybox> [VAR=value ...]: runs the report the way an operator does, script on stdin
    local flavor="$1"
    shift
    local -a interp
    case "$flavor" in
        sh) interp=("$sh_bin" -s) ;;
        busybox) interp=("$bb_bin" sh -s) ;;
        *) die "unknown shell flavor $flavor" ;;
    esac
    before="$(snapshot)"
    rc=0
    env -i PATH="$bin:$real" CHECK_ROOT="$fake" TEST_DATA="$data" FAKE_ROOT="$fake" \
        REAL_READLINK="$real_readlink" REAL_LS="$real/ls" "$@" "${interp[@]}" < "$check" > "$tmp/out" 2> "$tmp/err" || rc=$?
}
show() { sed 's/^/    | /' "$tmp/out"; }
has() { grep -Eq -- "$1" "$tmp/out" || die "expected a line matching /$1/"$'\n'"$(show)"; }
hasnt() { ! grep -Eq -- "$1" "$tmp/out" || die "unexpected line matching /$1/"$'\n'"$(show)"; }
status() { [ "$rc" -eq "$1" ] || die "exit status $rc, expected $1"$'\n'"$(show)"$'\n'"$(cat "$tmp/err")"; }
read_only() {
    [ ! -s "$data/violations" ] || die "a command that could change state was called: $(cat "$data/violations")"
    if [ -f "$data/at-log" ]; then
        bad="$(sort -u "$data/at-log" | grep -vxE 'AT\+(CFUN\?|CEREG\?|CSQ|SPLBAND=0)' || true)"
        [ -z "$bad" ] || die "unexpected AT command(s): $bad"
    fi
    [ "$(snapshot)" = "$before" ] || die "the fake root or the UCI database changed"
    ! grep -Ff "$tmp/secrets.txt" "$tmp/out" "$tmp/err" > /dev/null || die "a secret reached the report"
}

# ---- Healthy router: no failure, nothing printed that must stay private -------------------
begin "healthy router"
go sh
status 0
for line in \
    '^PASS hardware board_name: tozed,zlt-s12-pro$' \
    '^PASS OpenWrt release: 25.12.6$' \
    '^PASS CeylonWRT image version: 1.0.0-rc14$' \
    '^PASS hostname: CeylonWRT$' \
    '^PASS LAN address: 192.168.2.1$' \
    '^PASS HTTPS redirect \(uhttpd\): 1$' \
    '^PASS saved LTE bands: 3 8 40$' \
    '^PASS access point CeylonWRT_2.4G encryption: psk2\+ccmp$' \
    '^PASS access point CeylonWRT_5G uses a factory-format random passphrase \(length 36\)$' \
    '^INFO both access points share one passphrase' \
    '^PASS LTE interface is up$' \
    '^PASS LTE has an IPv4 address on its DHCP interface LTE_4 \(not printed\)$' \
    '^PASS default IPv4 route present: device wwan0, metric 2$' \
    '^PASS /dev/lt72a-ncm points to the NCM control port \(ttyUSB3\)$' \
    '^PASS AT port is ttyUSB5, not the NCM control port$' \
    '^PASS modem radio is on \(CFUN level 1\)$' \
    '^PASS registered on the LTE network \(status 1\)$' \
    '^~signal quality CSQ: 21$' \
    '^PASS active LTE bands match the saved selection: 3 8 40$' \
    '^PASS service enabled at boot: modemband-restore$' \
    '^PASS daemon running: modem-leds-monitor$' \
    '^PASS telnetd is not running$' \
    '^INFO TCP port 80 listens on all interfaces' \
    '^PASS TCP port 22 listens on a specific address only$' \
    '^PASS nothing listens on TCP port 23$' \
    '^PASS the wan input chain has no accept rule for ports 22, 23, 80, 443, 7681$' \
    '^PASS a root password is set$' \
    '^PASS no authorized SSH keys are installed$' \
    '^PASS uhttpd.key is readable by its owner only \(-rw-------\)$' \
    '^PASS built into the read-only image: /etc/uci-defaults/99-techdisk-defaults$' \
    '^PASS no first-boot provisioning error in the system log$' \
    '^~log: .*modemband-restore: Active LTE bands' \
    '^~log: .*CEREG=.\+CEREG: 2,2,"\.\.\.","\.\.\.",7' \
    '^~log: .*a SIM identifier \[number\] reached the log' \
    '^PASS=[0-9]+ FAIL=0 WARN=0 '; do
    has "$line"
done
hasnt '^(FAIL|WARN) '
hasnt 'daemon.notice netifd'
[ ! -s "$tmp/err" ] || die "the report wrote to stderr: $(cat "$tmp/err")"
grep -q '^flock -x lt72a-at.lock$' "$data/calls" || die "the AT queries were not serialized with flock"
[ "$(sort -u "$data/at-log" | tr '\n' ' ')" = 'AT+CEREG? AT+CFUN? AT+CSQ AT+SPLBAND=0 ' ] || die "unexpected AT queries: $(cat "$data/at-log")"
grep -q '^ping ' "$data/calls" 2>/dev/null && die "ping ran without CHECK_NET=1"
read_only
[ -z "${ROUTER_CHECK_SHOW:-}" ] || show

# ---- The same facts under BusyBox ash (the router shell) ----------------------------------
if [ -n "$bb_bin" ]; then
    begin "busybox ash"
    go sh CHECK_AT=0
    cp "$tmp/out" "$tmp/out.dash"
    go busybox CHECK_AT=0
    status 0
    for heading in 'Identity' 'Factory defaults' 'Wi-Fi' 'Credentials'; do
        for f in out.dash out; do
            awk -v h="== $heading" '/^== / { on = (index($0, h) == 1) } on && !/^~/ { print }' "$tmp/$f" > "$tmp/section.$f"
        done
        [ -s "$tmp/section.out" ] || die "section '$heading' is empty under BusyBox"
        cmp -s "$tmp/section.out.dash" "$tmp/section.out" || die "section '$heading' differs between dash and BusyBox ash"$'\n'"$(diff "$tmp/section.out.dash" "$tmp/section.out" || true)"
    done
fi

# ---- Options -------------------------------------------------------------------------------
begin "CHECK_AT=0"
go sh CHECK_AT=0
status 0
has 'modem AT queries skipped'
[ ! -e "$data/at-log" ] || die "AT commands were sent although CHECK_AT=0"
read_only

begin "CHECK_NET=1"
go sh CHECK_NET=1
status 0
has '^PASS ping to a public address works$'
has '^PASS DNS lookup works$'
[ "$(grep -c '^ping ' "$data/calls")" -eq 1 ] && [ "$(grep -c '^nslookup ' "$data/calls")" -eq 1 ] || die "expected exactly one ping and one DNS lookup"
read_only
go sh CHECK_NET=1 FAKE_PING_RC=1 FAKE_DNS_RC=1
status 1
has '^FAIL ping to a public address failed$'
has '^FAIL DNS lookup failed$'

begin "not an OpenWrt system"
go sh PATH="$real"
status 2
has '^FAIL the UCI tool was not found'
hasnt '^== '

begin "board name from ubus"
rm -f "$fake/tmp/sysinfo/board_name"
go sh
status 0
has '^PASS hardware board_name: tozed,zlt-s12-pro$'
read_only

# ---- Defects must be reported and make the exit status non-zero ---------------------------
expect_fail() { # <exit status> <pattern>
    status "$1"
    has "$2"
    read_only
}
begin "wrong hardware"
echo 'other,board' > "$fake/tmp/sysinfo/board_name"
go sh
expect_fail 1 "^FAIL hardware board_name: expected 'tozed,zlt-s12-pro', got 'other,board'$"

begin "not a CeylonWRT image"
rm -f "$fake/etc/techdisk-release"
go sh
expect_fail 1 '^FAIL /etc/techdisk-release is missing'

begin "wrong hostname"
db_set 'system.@system[0].hostname' OpenWrt
go sh
expect_fail 1 "^FAIL hostname: expected 'CeylonWRT', got 'OpenWrt'$"

begin "SSH on all interfaces"
db_del 'dropbear.@dropbear[0].Interface'
go sh
expect_fail 1 "^FAIL SSH listens on interface: expected 'lan', got 'unset'$"

begin "disabled access point"
db_set wireless.default_radio1.disabled 1
go sh
expect_fail 1 '^FAIL access point CeylonWRT_5G is disabled$'

begin "missing SSID"
db_set wireless.default_radio0.ssid Other
go sh
expect_fail 1 '^FAIL SSID CeylonWRT_2.4G is not configured$'

begin "WPS enabled and weak passphrase"
db_set wireless.default_radio0.wps_pushbutton 1
db_set wireless.default_radio1.key abc
go sh
expect_fail 1 '^FAIL access point CeylonWRT_2.4G has WPS push button on$'
has '^FAIL access point CeylonWRT_5G passphrase is shorter than 8 characters$'
has '^INFO access points use different passphrases$'

begin "custom passphrase"
db_set wireless.default_radio0.key 'my own long passphrase'
db_set wireless.default_radio1.key 'my own long passphrase'
go sh
status 0
has '^INFO access point CeylonWRT_2.4G uses a custom passphrase \(length 22\)$'
hasnt 'my own long passphrase'
read_only

begin "no wireless configuration"
awk 'index($0, "wireless.") != 1' "$data/uci.db" > "$data/uci.new" && mv "$data/uci.new" "$data/uci.db"
go sh
expect_fail 1 '^FAIL no radio sections in the wireless configuration$'

begin "LTE interface down"
sed -i 's/"up": true/"up": false/' "$data/ifstatus.json"
go sh
expect_fail 1 '^FAIL LTE interface is not up$'
hasnt '^PASS LTE has an IPv4 address'

begin "LTE without an address"
printf '{\n\t"up": true,\n\t"ipv4-address": [\n\n\t],\n\t"ipv6-address": [\n\t\t{\n\t\t\t"address": "2001:db8::1",\n\t\t\t"mask": 64\n\t\t}\n\t]\n}\n' > "$data/ifstatus.json"
rm -f "$data/ifstatus-LTE_4.json"
go sh
expect_fail 1 '^FAIL LTE has no IPv4 address$'

begin "LTE_4 without an address"
echo '{"up":true,"ipv4-address":[],"ipv6-address":[{"address":"2001:db8::1"}],"inactive":{"ipv4-address":[{"address":"100.64.12.34"}]}}' > "$data/ifstatus-LTE_4.json"
go sh
expect_fail 1 '^FAIL LTE has no IPv4 address$'

begin "LTE_4 down"
sed -i 's/"up": true/"up": false/' "$data/ifstatus-LTE_4.json"
go sh
expect_fail 1 '^FAIL LTE has no IPv4 address$'

begin "address on LTE itself (no DHCP child)"
echo '{"up":true,"ipv4-address":[{"address":"100.64.12.34","mask":30}],"ipv6-address":[]}' > "$data/ifstatus.json"
rm -f "$data/ifstatus-LTE_4.json"
go sh
status 0
has '^PASS LTE has an IPv4 address \(not printed\)$'
hasnt '100\.64\.12\.34'
hasnt '^FAIL '
read_only

begin "no default route"
: > "$data/route.txt"
go sh
expect_fail 1 '^FAIL no default IPv4 route$'

begin "NCM control port missing symlink"
rm -f "$fake/dev/lt72a-ncm"
go sh
expect_fail 1 '^FAIL /dev/lt72a-ncm is missing$'

begin "symlink to the wrong port"
rm -f "$fake/dev/lt72a-ncm"
ln -s "$fake/dev/ttyUSB5" "$fake/dev/lt72a-ncm"
go sh
expect_fail 1 "^FAIL /dev/lt72a-ncm points to 'ttyUSB5', expected 'ttyUSB3'$"

begin "modem not on USB"
echo 9999 > "$fake/sys/bus/usb/devices/1-1/idVendor"
go sh
expect_fail 1 '^FAIL modem 1782:4055 not found on USB$'
has '^== Services and exposure$'

begin "only the NCM control port exists"
rm -rf "$fake/sys/bus/usb/devices/1-1/1-1:1.11" "$fake/sys/bus/usb/devices/1-1/1-1:1.13"
go sh
expect_fail 1 '^FAIL AT port discovery found no port$'
[ ! -e "$data/at-log" ] || die "AT commands were sent without an AT port"

begin "discovery returns the NCM control port"
cat > "$fake/usr/lib/lt72a-modem.sh" <<EOF
lt72a_detect_at_port() { echo "$fake/dev/ttyUSB3"; }
lt72a_at() { echo "lt72a_at was called" >> "$data/violations"; }
EOF
go sh
expect_fail 1 '^FAIL AT port discovery returned the NCM control port; the modem was not queried$'

begin "radio switched off"
go sh FAKE_CFUN=0
expect_fail 1 '^FAIL modem radio is OFF \(CFUN level 0\)'

begin "modem searching and no signal value"
go sh FAKE_CEREG=2 FAKE_CSQ=99
status 0
has '^WARN not registered on the LTE network \(status 2'
has '^WARN signal quality is unknown \(CSQ 99\)'
read_only

begin "bands differ from the saved selection"
go sh FAKE_SPLBAND=0,0,0,132,0
status 0
has "^WARN active LTE bands '3 8' differ from the saved selection '3 8 40'$"
read_only

begin "cold boot on EDGE with an all-zero mask despite a working DHCP lease"
go sh FAKE_ACT=3 FAKE_SPLBAND=0,0,0,0,0
expect_fail 1 '^FAIL modem is on EDGE \(2G, AcT 3\), not LTE$'
has '^PASS LTE has an IPv4 address on its DHCP interface LTE_4'
has '^WARN modem reports an all-zero LTE band mask'
hasnt '^PASS registered on the LTE network'
hasnt '0C3D4E5F'

begin "LT72-A AcT 16 with a working DHCP lease"
go sh FAKE_ACT=16
status 0
has '^INFO registered \(status 1, AcT 16\); radio mode unspecified'
has '^PASS LTE has an IPv4 address on its DHCP interface LTE_4'
hasnt 'unconfirmed|registered on the LTE network|EDGE|0C3D4E5F'
read_only

begin "registration without an access technology"
go sh FAKE_ACT=
status 0
has '^WARN registered .* but LTE access technology is unconfirmed$'
hasnt '^PASS registered on the LTE network'
read_only

begin "all-zero mask is a warning, never a successful match"
go sh FAKE_SPLBAND=0,0,0,0,0
status 0
has "^WARN modem reports an all-zero LTE band mask; saved selection '3 8 40' is unconfirmed$"
hasnt '^PASS active LTE bands'
read_only

begin "truncated band response"
go sh FAKE_SPLBAND=0,0,0,0
status 0
has '^WARN could not read the active LTE bands$'
hasnt 'all-zero LTE band mask'
read_only

begin "service disabled"
rm -f "$fake/etc/rc.d/S93modem-watchdog"
go sh
expect_fail 1 '^FAIL service not enabled at boot: modem-watchdog$'

begin "telnet exposed"
echo '  777 root       700 S    /usr/sbin/telnetd -l /bin/login' >> "$data/ps.txt"
echo 'tcp        0      0 0.0.0.0:23              0.0.0.0:*               LISTEN' >> "$data/netstat.txt"
go sh
expect_fail 1 '^FAIL telnetd is running$'
has '^FAIL something listens on TCP port 23 \(telnet\)$'

begin "management port open on the wan side"
sed -i 's/^\t\tjump reject_from_wan/\t\ttcp dport { 22, 80 } counter packets 1 bytes 60 accept\n\t\tjump reject_from_wan/' "$data/nft.txt"
go sh
expect_fail 1 '^FAIL the wan input chain accepts a management port$'

begin "port range covering a management port on the wan side"
sed -i 's/^\t\tjump reject_from_wan/\t\ttcp dport 1-1024 accept\n\t\tjump reject_from_wan/' "$data/nft.txt"
go sh
expect_fail 1 '^FAIL the wan input chain accepts a management port$'

begin "unreadable process and socket lists"
rm -f "$data/ps.txt" "$data/netstat.txt" "$data/nft.txt"
go sh
status 0
has '^WARN the process list could not be read'
has '^WARN the list of listening sockets could not be read'
has '^INFO firewall chain input_wan could not be read$'
hasnt '^PASS telnetd is not running$'
hasnt '^PASS nothing listens on TCP port 23$'
read_only

begin "authorized SSH key left behind"
echo 'ssh-ed25519 FAKEAUTHKEYDATA tester' > "$fake/etc/dropbear/authorized_keys"
go sh
status 0
has '^WARN 1 authorized SSH key\(s\) installed'
read_only

begin "root password not set and certificate files"
printf '%s\n' 'root::19000:0:99999:7:::' > "$fake/etc/shadow"
rm -f "$fake/etc/uhttpd.crt"
chmod 644 "$fake/etc/uhttpd.key"
go sh FAKE_KEY_MODE=-rw-r--r--
expect_fail 1 '^FAIL uhttpd.crt is missing'
has '^WARN root has no password yet'
has '^WARN uhttpd.key permissions are -rw-r--r--;'

begin "provisioning error and missing marker"
echo 'Fri Dec 18 10:00:02 2026 user.notice ceylonwrt-defaults: Wi-Fi provisioning failed' >> "$data/logread.txt"
db_del techdisk.meta.initialized
go sh
expect_fail 1 '^FAIL first-boot provisioning logged an error$'
has "^FAIL first-boot marker techdisk.meta.initialized: expected '1', got 'unset'$"

begin "file missing from the read-only image"
rm -f "$fake/rom/usr/sbin/modem-watchdog"
go sh
expect_fail 1 '^FAIL missing from the read-only image: /usr/sbin/modem-watchdog$'

echo 'Router check tests passed.'
