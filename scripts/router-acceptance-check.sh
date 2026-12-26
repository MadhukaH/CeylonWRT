#!/bin/sh
# SPDX-License-Identifier: GPL-2.0-only
# CeylonWRT - read-only acceptance report for a router that runs a CeylonWRT image.
#
# Run it from a trusted computer ONLY with the router owner's authorization for this task:
#   ssh root@192.168.2.1 'sh -s' < scripts/router-acceptance-check.sh
# Options (put them in the remote command, e.g. 'CHECK_AT=0 sh -s'):
#   CHECK_AT=0   skip the read-only modem AT queries (default: run them)
#   CHECK_NET=1  also send one ping and one DNS lookup (uses a little LTE data)
#
# Guarantees, enforced by tests/router-check-test.sh:
#   - changes no setting, file, service, interface or modem state. The only AT commands sent
#     are the reads AT+CFUN?, AT+CEREG?, AT+CSQ and AT+SPLBAND=0 (the band query that modemband
#     uses), serialized with the project's flock; the lock file in tmpfs is the only side effect.
#   - never prints Wi-Fi keys, password hashes, SSH keys, MAC addresses, modem or SIM
#     identifiers, cell identifiers or the public IP address.
#   - exit status 0 = no FAIL line, 1 = at least one FAIL, 2 = not an OpenWrt system.
# Lines that start with a tilde change from run to run (time, signal, log lines). To compare
# two reports, drop them first:  grep -v '^~' before.txt > a; grep -v '^~' after.txt > b; diff a b
# CHECK_ROOT is a test hook that prefixes every file path; leave it unset on a router.

R="${CHECK_ROOT:-}"
CHECK_AT="${CHECK_AT:-1}"
CHECK_NET="${CHECK_NET:-0}"
PASS=0
FAIL=0
WARN=0
INFO=0

say()     { printf '%s\n' "$*"; }
pass()    { PASS=$((PASS + 1)); say "PASS $*"; }
fail()    { FAIL=$((FAIL + 1)); say "FAIL $*"; }
warn()    { WARN=$((WARN + 1)); say "WARN $*"; }
info()    { INFO=$((INFO + 1)); say "INFO $*"; }
vol()     { say "~$*"; }
section() { say ""; say "== $*"; }
have()    { command -v "$1" >/dev/null 2>&1; }

# scrub - hide quoted values (cell identifiers) and long numbers (SIM or modem identifiers) in log lines
scrub() { sed -e 's/"[^"]*"/"..."/g' -e 's/[0-9]\{10,\}/[number]/g'; }

# u KEY - print one UCI value (nothing when unset)
u() { uci -q get "$1" 2>/dev/null; }

# expect LABEL ACTUAL WANTED
expect() {
    if [ "$2" = "$3" ]; then
        pass "$1: $2"
    else
        fail "$1: expected '$3', got '${2:-unset}'"
    fi
}

# var_of FILE NAME - value of NAME='value' in a shell-style file
var_of() {
    grep "^$2=" "$1" 2>/dev/null | head -n 1 | cut -d= -f2- | tr -d "'\""
}

# zone_index NAME - index of the firewall zone called NAME
zone_index() {
    zi=0
    while [ "$zi" -lt 16 ]; do
        [ -n "$(u "firewall.@zone[$zi]")" ] || return 1
        if [ "$(u "firewall.@zone[$zi].name")" = "$1" ]; then
            echo "$zi"
            return 0
        fi
        zi=$((zi + 1))
    done
    return 1
}

check_identity() {
    section "Identity"
    board="$(cat "$R/tmp/sysinfo/board_name" 2>/dev/null)"
    [ -n "$board" ] || board="$(ubus call system board 2>/dev/null | sed -n 's/.*"board_name": *"\([^"]*\)".*/\1/p' | head -n 1)"
    expect "hardware board_name" "$board" "tozed,zlt-s12-pro"
    rel="$(var_of "$R/etc/openwrt_release" DISTRIB_RELEASE)"
    if [ "$rel" = "25.12.6" ]; then
        pass "OpenWrt release: $rel"
    else
        warn "OpenWrt release is '${rel:-unknown}', 25.12.6 was expected"
    fi
    info "OpenWrt revision: $(var_of "$R/etc/openwrt_release" DISTRIB_REVISION)"
    ver="$(var_of "$R/etc/techdisk-release" TECHDISK_VERSION)"
    if [ -n "$ver" ]; then
        pass "CeylonWRT image version: $ver"
    else
        fail "/etc/techdisk-release is missing: not a CeylonWRT image"
    fi
    info "kernel: $(uname -r)"
    vol "time: $(date '+%Y-%m-%d %H:%M:%S %z')"
    vol "uptime seconds: $(cut -d. -f1 "$R/proc/uptime" 2>/dev/null)"
}

check_defaults() {
    section "Factory defaults"
    expect "first-boot marker techdisk.meta.initialized" "$(u techdisk.meta.initialized)" "1"
    expect "hostname" "$(u 'system.@system[0].hostname')" "CeylonWRT"
    expect "time zone name" "$(u 'system.@system[0].zonename')" "Asia/Colombo"
    expect "LAN address" "$(u network.lan.ipaddr)" "192.168.2.1"
    expect "LAN netmask" "$(u network.lan.netmask)" "255.255.255.0"
    expect "DHCP start" "$(u dhcp.lan.start)" "100"
    expect "DHCP limit" "$(u dhcp.lan.limit)" "150"
    expect "HTTPS redirect (uhttpd)" "$(u uhttpd.main.redirect_https)" "1"
    expect "DNS rebinding filter (uhttpd)" "$(u uhttpd.main.rfc1918_filter)" "1"
    expect "SSH listens on interface" "$(u 'dropbear.@dropbear[0].Interface')" "lan"
    expect "Web terminal interface" "$(u 'ttyd.@ttyd[0].interface')" "@lan"
    expect "statistics data directory (RAM only)" "$(u luci_statistics.collectd_rrdtool.DataDir)" "/tmp/rrd"
    expect "LuCI theme" "$(u luci.main.mediaurlbase)" "/luci-static/argon"
    bands="$(u 'modemband.@modemband[0].saved_bands')"
    if [ "$bands" = "3 8 40" ]; then
        pass "saved LTE bands: $bands"
    else
        warn "saved LTE bands are '${bands:-unset}' (the factory default is '3 8 40')"
    fi
}

check_wifi() {
    section "Wi-Fi (keys are never printed)"
    radios="$(uci -q show wireless 2>/dev/null | sed -n 's/^wireless\.\([^.=]*\)=wifi-device$/\1/p')"
    [ -n "$radios" ] || fail "no radio sections in the wireless configuration"
    for rd in $radios; do
        expect "radio $rd country" "$(u "wireless.$rd.country")" "LK"
        if [ "$(u "wireless.$rd.disabled")" = "1" ]; then
            fail "radio $rd is disabled"
        else
            pass "radio $rd is enabled"
        fi
    done
    ifaces="$(uci -q show wireless 2>/dev/null | sed -n 's/^wireless\.\([^.=]*\)=wifi-iface$/\1/p')"
    seen24=0
    seen5=0
    first_key=""
    same_key=1
    for wi in $ifaces; do
        [ "$(u "wireless.$wi.mode")" = "ap" ] || continue
        ssid="$(u "wireless.$wi.ssid")"
        case "$ssid" in
            CeylonWRT_2.4G) seen24=1 ;;
            CeylonWRT_5G) seen5=1 ;;
        esac
        expect "access point $ssid encryption" "$(u "wireless.$wi.encryption")" "psk2+ccmp"
        if [ "$(u "wireless.$wi.disabled")" = "1" ]; then
            fail "access point $ssid is disabled"
        else
            pass "access point $ssid is enabled"
        fi
        case "$(u "wireless.$wi.wps_pushbutton")" in
            ''|0) pass "access point $ssid has WPS push button off" ;;
            *) fail "access point $ssid has WPS push button on" ;;
        esac
        wkey="$(u "wireless.$wi.key")"
        klen=${#wkey}
        kind=custom
        case "$wkey" in
            ????????-????-4???-[89ab]???-????????????) kind=factory ;;
        esac
        case "$wkey" in
            *[!0-9a-f-]*) kind=custom ;;
        esac
        if [ "$klen" -lt 8 ]; then
            fail "access point $ssid passphrase is shorter than 8 characters"
        elif [ "$kind" = "factory" ]; then
            pass "access point $ssid uses a factory-format random passphrase (length $klen)"
        else
            info "access point $ssid uses a custom passphrase (length $klen)"
        fi
        if [ -z "$first_key" ]; then
            first_key="$wkey"
        elif [ "$first_key" != "$wkey" ]; then
            same_key=0
        fi
    done
    if [ "$seen24" -eq 1 ]; then
        pass "SSID CeylonWRT_2.4G is configured"
    else
        fail "SSID CeylonWRT_2.4G is not configured"
    fi
    if [ "$seen5" -eq 1 ]; then
        pass "SSID CeylonWRT_5G is configured"
    else
        fail "SSID CeylonWRT_5G is not configured"
    fi
    if [ "$same_key" -eq 1 ]; then
        info "both access points share one passphrase (the factory design)"
    else
        info "access points use different passphrases"
    fi
    unset wkey first_key
}

interface_up() {
    grep -Eq '"up"[[:space:]]*:[[:space:]]*true[[:space:]]*[,}]'
}

# Limit the search to the IPv4 array, even for compact JSON with IPv6 entries.
has_ipv4_address() {
    awk '
        { status = status $0 }
        END {
            # netifd appends another ipv4-address array under inactive.
            sub(/"inactive"[[:space:]]*:[[:space:]]*\{.*/, "", status)
            if (!sub(/^.*"ipv4-address"[[:space:]]*:[[:space:]]*\[/, "", status)) exit 1
            if (!sub(/\].*$/, "", status)) exit 1
            exit !(status ~ /"address"[[:space:]]*:[[:space:]]*"[0-9]+\.[0-9]+\.[0-9]+\.[0-9]+"/)
        }'
}

check_network() {
    section "Network and LTE"
    expect "LTE protocol" "$(u network.LTE.proto)" "ncm"
    expect "LTE control device" "$(u network.LTE.device)" "/dev/lt72a-ncm"
    expect "LTE PDP type" "$(u network.LTE.pdptype)" "ipv4"
    expect "LTE metric" "$(u network.LTE.metric)" "2"
    expect "LTE auto start" "$(u network.LTE.auto)" "1"
    wz="$(zone_index wan)"
    if [ -z "$wz" ]; then
        fail "firewall zone wan not found"
    else
        expect "wan zone input policy" "$(u "firewall.@zone[$wz].input")" "REJECT"
        expect "wan zone masquerading" "$(u "firewall.@zone[$wz].masq")" "1"
        case " $(u "firewall.@zone[$wz].network") " in
            *" LTE "*) pass "LTE belongs to the wan firewall zone" ;;
            *) fail "LTE is not in the wan firewall zone" ;;
        esac
    fi
    if ! st="$(ifstatus LTE 2>/dev/null)" || [ -z "$st" ]; then
        fail "ifstatus LTE returned nothing"
    elif ! printf '%s\n' "$st" | interface_up; then
        fail "LTE interface is not up"
    else
        pass "LTE interface is up"
        # Protocol ncm hands the DHCP lease to a dynamic child interface called LTE_4, so LTE
        # itself has an empty ipv4-address list on a working modem. Look at the child next.
        if printf '%s\n' "$st" | has_ipv4_address; then
            pass "LTE has an IPv4 address (not printed)"
        elif st4="$(ifstatus LTE_4 2>/dev/null)" &&
             printf '%s\n' "$st4" | interface_up &&
             printf '%s\n' "$st4" | has_ipv4_address; then
            pass "LTE has an IPv4 address on its DHCP interface LTE_4 (not printed)"
        else
            fail "LTE has no IPv4 address"
        fi
    fi
    route="$(ip -4 route show default 2>/dev/null | head -n 1)"
    if [ -n "$route" ]; then
        rdev="$(printf '%s\n' "$route" | sed -n 's/.* dev \([^ ]*\).*/\1/p')"
        rmet="$(printf '%s\n' "$route" | sed -n 's/.* metric \([0-9]*\).*/\1/p')"
        pass "default IPv4 route present: device ${rdev:-unknown}, metric ${rmet:-0}"
    else
        fail "no default IPv4 route"
    fi
    if [ "$CHECK_NET" = "1" ]; then
        if ping -c 1 -W 3 1.1.1.1 >/dev/null 2>&1; then pass "ping to a public address works"; else fail "ping to a public address failed"; fi
        if nslookup openwrt.org >/dev/null 2>&1; then pass "DNS lookup works"; else fail "DNS lookup failed"; fi
    else
        info "ping and DNS checks skipped (set CHECK_NET=1 to run them)"
    fi
}

check_modem() {
    section "Modem (TOZED LT72-A, USB 1782:4055)"
    usb=""
    for ud in "$R"/sys/bus/usb/devices/*; do
        [ -f "$ud/idVendor" ] && [ -f "$ud/idProduct" ] || continue
        if [ "$(cat "$ud/idVendor" 2>/dev/null)" = "1782" ] && [ "$(cat "$ud/idProduct" 2>/dev/null)" = "4055" ]; then
            usb="$ud"
            break
        fi
    done
    if [ -z "$usb" ]; then
        fail "modem 1782:4055 not found on USB"
        return
    fi
    pass "modem 1782:4055 is present on USB"
    ncm_tty=""
    for tp in "$usb"/*:1.*/ttyUSB*; do
        [ -e "$tp" ] || continue
        iface="${tp%/*}"
        iface="${iface##*:}"
        info "serial port: interface $iface is ${tp##*/}"
        [ "$iface" = "1.8" ] && ncm_tty="${tp##*/}"
    done
    link="$R/dev/lt72a-ncm"
    if [ -L "$link" ]; then
        tgt="$(readlink -f "$link" 2>/dev/null)"
        if [ -n "$ncm_tty" ] && [ "$tgt" = "$R/dev/$ncm_tty" ]; then
            pass "/dev/lt72a-ncm points to the NCM control port ($ncm_tty)"
        else
            fail "/dev/lt72a-ncm points to '${tgt##*/}', expected '${ncm_tty:-the interface 1.8 port}'"
        fi
    else
        fail "/dev/lt72a-ncm is missing"
    fi

    port=""
    lib="$R/usr/lib/lt72a-modem.sh"
    if [ -f "$lib" ]; then
        # shellcheck disable=SC1090
        . "$lib"
        port="$(lt72a_detect_at_port 1.11 2>/dev/null)"
        if [ -z "$port" ]; then
            fail "AT port discovery found no port"
        elif [ -n "$ncm_tty" ] && [ "$port" = "$R/dev/$ncm_tty" ]; then
            fail "AT port discovery returned the NCM control port; the modem was not queried"
            port=""
        else
            pass "AT port is ${port##*/}, not the NCM control port"
        fi
    else
        warn "modem helper library is missing; modem queries skipped"
    fi
    if [ -z "$port" ]; then
        return
    fi
    if [ "$CHECK_AT" = "0" ]; then
        info "modem AT queries skipped (CHECK_AT=0)"
        return
    fi
    resp="$(lt72a_at "$port" 'AT+CFUN?' '+CFUN:' 2>/dev/null </dev/null | tr -d '\r')"
    cfun="$(printf '%s\n' "$resp" | sed -n 's/^+CFUN: *\([0-9]*\).*/\1/p' | head -n 1)"
    case "$cfun" in
        1) pass "modem radio is on (CFUN level 1)" ;;
        0) fail "modem radio is OFF (CFUN level 0): see docs/HARDWARE_ACCEPTANCE.md" ;;
        '') warn "no answer about the modem functionality level" ;;
        *) warn "modem functionality level is $cfun" ;;
    esac
    # LT72-A can return status 1 even on EDGE. Read AcT from the same
    # solicited response without printing the tracking area or cell ID.
    resp="$(lt72a_at "$port" 'AT+CEREG?' '+CEREG:' 2>/dev/null </dev/null)" || resp=""
    registration="$(printf '%s\n' "$resp" | awk -F, '
        /^\+CEREG: *[0-9]+,/ {
            gsub(/[[:space:]]/, "", $2)
            gsub(/[[:space:]]/, "", $5)
            if ($2 ~ /^[0-9]$/) result = $2 ":" ($5 ~ /^[0-9]+$/ ? $5 : "")
        }
        END {print result}')"
    reg="${registration%:*}"
    case "$registration" in
        1:7|5:7) pass "registered on the LTE network (status $reg)" ;;
        1:16|5:16) info "registered (status $reg, AcT 16); radio mode unspecified, check data separately" ;;
        1:3|5:3) fail "modem is on EDGE (2G, AcT 3), not LTE" ;;
        1:*|5:*) warn "registered (status $reg) but LTE access technology is unconfirmed" ;;
        '') warn "no answer about LTE registration" ;;
        *) warn "not registered on the LTE network (status $reg; 2 = searching, 3 = denied)" ;;
    esac
    resp="$(lt72a_at "$port" 'AT+CSQ' '+CSQ:' 2>/dev/null </dev/null | tr -d '\r')"
    csq="$(printf '%s\n' "$resp" | sed -n 's/^+CSQ: *\([0-9]*\),.*/\1/p' | head -n 1)"
    if [ -z "$csq" ] || [ "$csq" = "99" ]; then
        warn "signal quality is unknown (CSQ ${csq:-none}); the LED monitor then falls back to RSRP"
    else
        vol "signal quality CSQ: $csq"
    fi
    handler="$R/usr/share/modemband/17824055"
    if [ -f "$handler" ]; then
        # shellcheck disable=SC1090
        . "$handler"
        active="$(MODEMBAND_REPORT_ZERO=1 getbands 2>/dev/null)" || active=""
        saved="$(u 'modemband.@modemband[0].saved_bands')"
        if [ -z "$active" ]; then
            warn "could not read the active LTE bands"
        elif [ "$active" = zero-mask ]; then
            warn "modem reports an all-zero LTE band mask; saved selection '$saved' is unconfirmed"
        elif [ "$active" = "$saved" ]; then
            pass "active LTE bands match the saved selection: $active"
        else
            warn "active LTE bands '$active' differ from the saved selection '$saved'"
        fi
    fi
}

check_services() {
    section "Services and exposure"
    for sv in modemband-restore modem-watchdog modem-leds wifi-led; do
        if ls "$R"/etc/rc.d/S*"$sv" >/dev/null 2>&1; then
            pass "service enabled at boot: $sv"
        else
            fail "service not enabled at boot: $sv"
        fi
    done
    psout="$(ps w 2>/dev/null)"
    if [ -z "$psout" ]; then
        warn "the process list could not be read; daemon and telnet checks skipped"
    else
        for dm in modem-leds-monitor wifi-led-monitor; do
            case "$psout" in
                *"/usr/sbin/$dm"*) pass "daemon running: $dm" ;;
                *) warn "daemon not running: $dm (see the system log lines below)" ;;
            esac
        done
        terminal_enabled="$(u 'ttyd.@ttyd[0].enabled')"
        for pr in dropbear uhttpd ttyd collectd; do
            if [ "$pr" = ttyd ] && [ "$terminal_enabled" != 1 ]; then
                case "$psout" in *"/usr/bin/ttyd "*) fail "web terminal running without opt-in" ;; esac
                continue
            fi
            case "$psout" in
                *"$pr"*) pass "process running: $pr" ;;
                *) warn "process not running: $pr" ;;
            esac
        done
        case "$psout" in
            *telnetd*) fail "telnetd is running" ;;
            *) pass "telnetd is not running" ;;
        esac
    fi
    ns="$(netstat -ln 2>/dev/null)"
    if [ -z "$ns" ]; then
        warn "the list of listening sockets could not be read; port checks skipped"
    else
        for lp in 22 80 443 7681; do
            if [ "$lp" = 7681 ] && [ "$(u 'ttyd.@ttyd[0].enabled')" != 1 ]; then
                continue
            fi
            addrs="$(printf '%s\n' "$ns" | awk -v p="$lp" '$1 ~ /^tcp/ && $4 ~ ("[:.]" p "$") { print $4 }')"
            if [ -z "$addrs" ]; then
                warn "nothing listens on TCP port $lp"
            elif printf '%s\n' "$addrs" | grep -Eq '^(0\.0\.0\.0|::|\*)[:.]'; then
                info "TCP port $lp listens on all interfaces (the firewall protects the wan side)"
            else
                pass "TCP port $lp listens on a specific address only"
            fi
        done
        if printf '%s\n' "$ns" | awk '$1 ~ /^tcp/ && $4 ~ /[:.]23$/ { found = 1 } END { exit !found }'; then
            fail "something listens on TCP port 23 (telnet)"
        else
            pass "nothing listens on TCP port 23"
        fi
    fi
    if have nft; then
        chain="$(nft -nn list chain inet fw4 input_wan 2>/dev/null)"
        if [ -z "$chain" ]; then
            info "firewall chain input_wan could not be read"
        elif printf '%s\n' "$chain" | wan_accepts_management_port; then
            fail "the wan input chain accepts a management port"
        else
            pass "the wan input chain has no accept rule for ports 22, 23, 80, 443, 7681"
        fi
    else
        info "nft is not available; wan exposure was not checked"
    fi
}

# wan_accepts_management_port - reads "nft -nn list chain" text on stdin; succeeds when an
# accept rule matches a management port. Only the dport expression is read, never the packet
# counters, so "packets 80" cannot be mistaken for port 80.
wan_accepts_management_port() {
    awk -v ports="22 23 80 443 7681" '
        BEGIN {
            np = split(ports, mgmt, " ")
            alias["ssh"] = 22; alias["telnet"] = 23; alias["http"] = 80; alias["https"] = 443
        }
        /dport/ && /accept/ {
            if (match($0, /dport (\{[^}]*\}|[a-z0-9]+(-[0-9]+)?)/)) {
                spec = substr($0, RSTART + 6, RLENGTH - 6)
                gsub(/[{} ]/, "", spec)
                n = split(spec, part, ",")
                for (i = 1; i <= n; i++) {
                    tok = part[i]
                    if (tok in alias) tok = alias[tok]
                    lo = tok
                    hi = tok
                    if (index(tok, "-")) {
                        split(tok, rng, "-")
                        lo = rng[1]
                        hi = rng[2]
                    }
                    for (j = 1; j <= np; j++) {
                        if (lo + 0 <= mgmt[j] + 0 && mgmt[j] + 0 <= hi + 0) hit = 1
                    }
                }
            }
        }
        END { exit !hit }
    '
}

check_credentials() {
    section "Credentials and certificates (values are never printed)"
    if grep -q '^root:' "$R/etc/shadow" 2>/dev/null; then
        rootpw="$(awk -F: '$1 == "root" { print $2 }' "$R/etc/shadow" 2>/dev/null)"
        case "$rootpw" in
            '') warn "root has no password yet (expected right after first boot; set one in LuCI)" ;;
            '!'*|'*'*) info "the root account is locked" ;;
            *) pass "a root password is set" ;;
        esac
        unset rootpw
    else
        warn "could not read the root entry in /etc/shadow"
    fi
    nkeys="$(grep -c '^[^#]' "$R/etc/dropbear/authorized_keys" 2>/dev/null)"
    if [ -z "$nkeys" ] || [ "$nkeys" = "0" ]; then
        pass "no authorized SSH keys are installed"
    else
        warn "$nkeys authorized SSH key(s) installed: remove any temporary key created for this task"
    fi
    for cf in uhttpd.crt uhttpd.key; do
        if [ -f "$R/etc/$cf" ]; then
            pass "$cf exists"
        else
            fail "$cf is missing (first-boot certificate not generated)"
        fi
    done
    if [ -f "$R/etc/uhttpd.key" ]; then
        kperm="$(ls -l "$R/etc/uhttpd.key" 2>/dev/null | cut -c1-10)"
        case "$kperm" in
            -r--------|-rw-------) pass "uhttpd.key is readable by its owner only ($kperm)" ;;
            *) warn "uhttpd.key permissions are $kperm; a private key should be readable by root only" ;;
        esac
    fi
}

check_persistence() {
    section "Built-in files and logs"
    for bf in etc/uci-defaults/99-techdisk-defaults etc/techdisk-release usr/lib/lt72a-modem.sh \
        usr/share/modemband/17824055 usr/sbin/modemband-restore usr/sbin/modem-watchdog \
        usr/sbin/modem-leds-monitor usr/sbin/wifi-led-monitor www/luci-static/techdisk/favicon.svg; do
        if [ -e "$R/rom/$bf" ]; then
            pass "built into the read-only image: /$bf"
        else
            fail "missing from the read-only image: /$bf"
        fi
    done
    vol "overlay files: $(find "$R/overlay/upper" -type f 2>/dev/null | wc -l | tr -d ' ')"
    info "LEDs present: $(ls "$R/sys/class/leds" 2>/dev/null | tr '\n' ' ')"
    logs="$(logread 2>/dev/null | grep -E 'ceylonwrt-defaults|modemband|modem-watchdog|modem-leds|wifi-led' | tail -n 12 | scrub)"
    if printf '%s\n' "$logs" | grep -q 'ceylonwrt-defaults'; then
        fail "first-boot provisioning logged an error"
    else
        pass "no first-boot provisioning error in the system log"
    fi
    printf '%s\n' "$logs" | while IFS= read -r ll; do
        [ -n "$ll" ] && vol "log: $ll"
    done
}

summary() {
    section "Summary"
    say "PASS=$PASS FAIL=$FAIL WARN=$WARN INFO=$INFO"
    if [ "$FAIL" -eq 0 ]; then
        say "RESULT: no failed check. Review every WARN and finish the manual steps in docs/HARDWARE_ACCEPTANCE.md"
    else
        say "RESULT: $FAIL failed check(s)"
    fi
}

main() {
    if ! have uci; then
        say "FAIL the UCI tool was not found: this is not an OpenWrt system"
        return 2
    fi
    say "CeylonWRT acceptance report (read-only)"
    check_identity
    check_defaults
    check_wifi
    check_network
    check_modem
    check_services
    check_credentials
    check_persistence
    summary
    [ "$FAIL" -eq 0 ]
}

main </dev/null
exit $?
