#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Inject service gates into byte-pinned OpenWrt scripts."""
from pathlib import Path
import hashlib
import sys
import urllib.request

BASE = "https://raw.githubusercontent.com/openwrt/openwrt/be3d18fc70e57c6bda02945756935599bf4bb56b/package/"
PINS = {
    "rpcd": ("system/rpcd/files/rpcd.init", "2a71c360ab2c42cb8e0dd99dd779b72c171a708d943da529f2d1d2a411d093e3"),
    "dropbear": ("network/services/dropbear/files/dropbear.init", "2bed21dcd3c6324c1ebfb75cf3c76952c0d258f33feacc675aec200e64a63ab1"),
    "uhttpd": ("network/services/uhttpd/files/uhttpd.init", "c1848f3e6316aa52fb077335bd5780976f6d4cba3e677c21cf1e0a710bd6b79c"),
    "console": ("base-files/files/usr/libexec/login.sh", "8f227ddfd76178caa9f247a5ef85e69ad13ba62ce216616dfad278e387e6ad40"),
}


def stage(root, name, data):
    if hashlib.sha256(data).hexdigest() != PINS[name][1]:
        raise ValueError(name)
    src = data.decode()
    dest = root / "etc/init.d" / name
    marker = "start_service()" + ("\n" if name == "dropbear" else " ") + "{\n"
    guard = "\t. /usr/lib/first-login.sh || return 1\n"
    if name == "console":
        marker = "#!/bin/sh\n"
        dest = root / "usr/libexec/login.sh"
        guard = """. /usr/lib/first-login.sh || exit 1
[ "$(root_state)" = ready ] || { echo 'Complete HTTPS enrollment on LAN first.'; exit 1; }
"""
    elif name == "uhttpd":
        guard += """\tcase "$(root_state)" in
\t\tready) ;;
\t\tempty) start_setup; return $? ;;
\t\t*) return 1 ;;
\tesac
"""
    else:
        guard += '\t[ "$(root_state)" = ready ] || return 1\n'
    if src.count(marker) != 1:
        raise ValueError(name)
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_bytes(src.replace(marker, marker + guard).encode())
    dest.chmod(0o755)


if __name__ == "__main__":
    for service, (path, _) in PINS.items():
        with urllib.request.urlopen(BASE + path, timeout=45) as response:
            stage(Path(sys.argv[1]), service, response.read())
