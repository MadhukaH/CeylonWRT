#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Exercise the staged policies without touching the host or a router."""
import io
import hashlib
import json
import os
from pathlib import Path
import runpy
import shutil
import subprocess
import tarfile
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
BASH = (str(Path(shutil.which("git")).parents[1] / "bin/bash.exe")
        if os.name == "nt" else "bash")


def source(path):
    return (ROOT / path).read_text(encoding="utf-8")


def shell(script):
    with tempfile.TemporaryDirectory() as work:
        result = subprocess.run([BASH, "--noprofile", "--norc", "-s"], cwd=work,
                                input=script.encode(), capture_output=True, timeout=40)
    if result.returncode:
        raise AssertionError(result.stderr.decode(errors="replace")[-1000:])


class Policies(unittest.TestCase):
    def test_monitor_backoff(self):
        script = source("files/usr/sbin/modem-watchdog")
        body = script[script.index("monitor_lte()"):].split("\n}", 1)[0] + "\n}"
        shell(body.replace('"$0"', "worker") + """
worker() {
    if [ "$1" = --recover ] || [ "$1" = --startup ]; then echo R >> events; return; fi
    [ "$ticks" = 2 ]
}
check_saved_mask() { echo M >> events; }
lt72a_auto_allowed() { [ "$ticks" != 6 ]; }
sleep() {
    if [ "$cooldown" = 15 ]; then echo B >> events; fi
    [ "$ticks" -lt 8 ]
}
monitor_lte
[ "$(tr -d '\\n' < events)" = RMRB ] || { cat events >&2; exit 1; }
""")

    def test_manual_disconnect(self):
        library = source("files/usr/lib/lt72a-modem.sh")
        body = source("files/usr/sbin/modemband-restore").split("# Prevent concurrent")[0]
        shell(library + "\n" + body.replace(". /usr/lib/lt72a-modem.sh", ":") + """
uci() { echo "$auto"; }
ubus() { echo "$state"; }
jsonfilter() { cat; }
lt72a_detect_at_port() { touch touched; return 1; }
sleep() { :; }
logger() { :; }
auto=0; state=true; run_restore
auto=1; state=false; run_restore
state=; run_restore
[ ! -e touched ] || exit 1
state=true; lt72a_auto_allowed
""")

    def test_terminal(self):
        script = source("files/etc/init.d/ttyd").replace("/etc/shadow", "shadow")
        script = script.replace("/sys/class/net/", "./").replace(". /lib/functions/network.sh", ":")
        shell(script + r"""
mkdir br-lan
uci() {
    case "$3" in
        *.enabled) echo "$enabled" ;;
        *.interface) echo "$iface" ;;
        *.port) echo 7681 ;;
        *.cert|*.key) echo tls ;;
    esac
}
procd_open_instance() { touch started; }
procd_set_param() { echo "$*" >> args; }
procd_close_instance() { :; }
network_get_device() { device="$dev"; [ -n "$dev" ]; }
echo 'root::' > shadow
enabled=1; iface=@lan; dev=br-lan; start_service && exit 1
echo 'root:$example$hash:' > shadow
echo mock > tls
enabled=0; start_service
enabled=1; iface=@wan; start_service && exit 1
iface=@lan; dev=; start_service && exit 1
dev=br-lan; rm tls; start_service && exit 1
[ ! -e started ] || exit 1
echo mock > tls; start_service || exit 1
grep -q 'ttyd -i br-lan -p 7681 -S .* -O -W /bin/login' args
""")

    def test_terminal_transport(self):
        patch = source("patches/ttyd/001-http1-websocket.patch")
        self.assertIn('+    info.alpn = "http/1.1";', patch)
        self.assertLess(patch.index("info.alpn"), patch.index("lws_create_vhost"))
        service = source("files/etc/init.d/ttyd")
        self.assertIn('command /usr/bin/ttyd -i "$device"', service)
        self.assertIn('-S -C "$cert" -K "$key" -O -W /bin/login', service)
        self.assertNotIn("dd of=", service)
        self.assertIn("ttyd.@ttyd[0].enabled='0'", source("files/etc/uci-defaults/99-techdisk-defaults"))

    def test_provisioning(self):
        s = source("files/etc/uci-defaults/99-techdisk-defaults")
        s = s.replace(". /lib/functions.sh", ":").replace(". /etc/techdisk-release", "TECHDISK_VERSION=fixture")
        s = s.replace("/etc/config/", "cfg/").replace("/etc/init.d/", "svc/")
        s = s.replace("/proc/sys/kernel/random/uuid", "uuid")
        shell(r"""
mkdir cfg svc
for p in wireless firewall network dhcp dropbear uhttpd modemband system ttyd 3ginfo argon luci_statistics atcommands; do echo mock > "cfg/$p"; done
for p in modem-watchdog modemband-restore modem-leds wifi-led; do printf '#!/bin/sh\nexit 0\n' > "svc/$p"; chmod +x "svc/$p"; done
echo '12345678-1234-4abc-9def-123456789abc' > uuid
logger() { :; }
dd() { :; }
config_load() { :; }
config_foreach() {
    case "$2" in
        wifi-iface) "$1" default_radio0; "$1" default_radio1 ;;
        wifi-device) "$1" radio0; "$1" radio1 ;;
        zone) if [ "$problem" != missing ]; then "$1" wan; fi ;;
    esac
}
config_get() {
    local val
    case "$3" in
        device) val="$(echo "$2" | cut -d_ -f2)" ;;
        mode) val=ap ;;
        encryption) val=none ;;
        ssid) val=OpenWrt; if [ "$problem" = custom ]; then val=Personal; fi ;;
        network) val=lan; if [ "$problem" = guest ]; then val=guest; fi ;;
        band) val=2g; if [ "$2" = radio1 ]; then val=5g; fi ;;
        name) val=wan ;;
    esac
    printf -v "$1" '%s' "$val"
}
declare -A db
db[network.lan]=interface
db[network.lan.ipaddr]=192.168.1.1/24
uci() {
    if [ "$1" = -q ]; then shift; fi
    local k
    k="${2%%=*}"
    case "$1" in
        get)
            if [ "$problem" = direct ] && [ "$2" = 'dropbear.@dropbear[0].DirectInterface' ]; then echo usb0; return 0; fi
            if [ "$problem" = extra ] && [ "$2" = 'dropbear.@dropbear[1]' ]; then echo dropbear; return 0; fi
            if [ "$problem" = stale ] && [[ "$2" == wireless.*.key ]]; then echo weak; return 0; fi
            if [ "$problem" = partial ] && [ "$2" = wireless.default_radio1.key ]; then echo weak; return 0; fi
            if [ "$problem" = redirect ] && [ "$2" = uhttpd.main.redirect_https ]; then echo 0; return 0; fi
            [ -n "${db[$2]}" ] || return 1; echo "${db[$2]}" ;;
        set|add_list) db[$k]="${2#*=}" ;;
        commit)
            [ "$2" != "$problem" ] || return 1
            if [ "$2" = techdisk ]; then
                [ "${db[modemband.@modemband[0].iface]}" = LTE ] || return 1
                [ "${db[3ginfo.@3ginfo[0].network]}" = LTE ] || return 1
                [ "${db[argon.@global[0].mode]}" = normal ] || return 1
                [ "${db[luci_statistics.collectd.Interval]}" = 60 ] || return 1
                echo "${db[techdisk.meta.version]}" > complete; fi ;;
    esac
}
provision() (
""" + s + r"""
)
for problem in direct extra stale partial redirect missing guest custom network firewall wireless uhttpd modemband techdisk; do
    if provision; then echo "unexpected success $problem" >&2; exit 1; fi
    [ ! -e complete ] || exit 1
done
problem=none
provision || exit 1
grep -qx fixture complete
""")

    def test_stable_rejects_unreviewed(self):
        verify = runpy.run_path(str(ROOT / "scripts/verify-stable-release-source.py"))["verify"]
        if not json.loads(source("config/stable-inputs.json"))["manifest_sha256"]:
            with self.assertRaisesRegex(ValueError, "pending"):
                verify("absent")

    def test_stable_archive(self):
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            (root / "config").mkdir()
            script = root / "scripts/verify-stable-release-source.py"
            script.parent.mkdir()
            script.write_text(source("scripts/verify-stable-release-source.py"), encoding="utf8")
            verify = runpy.run_path(str(script))["verify"]
            commit = "a" * 40
            fields = "signed-release-evidence/cgi-io-notices.txt signed-release-evidence/variant-catalog.json signed-release-evidence/signed-source-comparison.json feed-recipes/openwrt-feed.tar feed-recipes/packages-feed.tar feed-recipes/luci.tar downloads/ca-certificates_20261130.tar.xz STABLE_INVENTORY.md file-comparison.json package-manifest.txt signed-release-evidence/target/sha256sums.asc signed-release-evidence/packages/sha256sums.asc signed-release-evidence/framework/openwrt.tar sdk-source.tar.gz corresponding-source.tar.gz"
            fields += " source-review.json target-build-recipes.tar MediaTek-Ralink-firmware.txt upstream-notice-index.json"
            for part in ("target", "packages", "archive"):
                for f in ("sha256sums", "sha256sums.asc", "feeds.buildinfo" if part == "target" else "feeds.conf"):
                    fields += f" signed-release-evidence/{part}/{f}"
            data = {k: b"fixture" for k in fields.split()}
            data["build-info.json"] = json.dumps(dict(version="1.0.0", git_commit=commit,
                device_profile="tozed_zlt-s12-pro", openwrt_release="25.12.7", sysupgrade_sha256="c"*64)).encode()
            hashes = {k: hashlib.sha256(v).hexdigest() for k, v in data.items()}
            sums = "".join(f"{h}  ./{k}\n" for k, h in hashes.items()).encode()
            data["SOURCE-SHA256SUMS"] = sums
            archive = root / "test.tar.gz"
            with tarfile.open(archive, "w:gz") as tar:
                for name, buf in data.items():
                    entry = tarfile.TarInfo("sources/" + name)
                    entry.size = len(buf)
                    tar.addfile(entry, io.BytesIO(buf))
            review = dict(commit=commit, review_sha256=hashes["source-review.json"], firmware_sha256="c"*64, manifest_sha256=hashlib.sha256(sums).hexdigest(),
                          pins={"build/" + k: v for k, v in hashes.items()})
            path = root / "config/stable-inputs.json"
            path.write_text(json.dumps(review))
            self.assertEqual(verify(archive), len(hashes))
            for key in ("commit", "manifest_sha256", "review_sha256", "firmware_sha256"):
                path.write_text(json.dumps({**review, key: "b" * len(review[key])}))
                with self.assertRaises(ValueError):
                    verify(archive)


if __name__ == "__main__":
    unittest.main()
