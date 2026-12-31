#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Extract verified Lucide Icons (ISC / Feather MIT) for Argon theme remediation.

Input:
  lucide-static-1.98.0.tgz
  URL: https://registry.npmjs.org/lucide-static/-/lucide-static-1.98.0.tgz
  License: ISC (with MIT for Feather-derived subset)

Outputs:
  branding/argon-icons/*.svg (26 icons)
  licenses/Lucide-ISC-MIT.txt
"""
import hashlib
from pathlib import Path
import sys
import tarfile

ROOT = Path(__file__).resolve().parents[1]
TARBALL_SHA256 = "1a9a1321e3653a2638814ca49aaa6923479e37f2f39aa02c7515b06e63d9ad26"

# Argon icon filename -> Lucide static icon filename (26 legacy argon.woff2 icons)
ICON_MAP = {
    "asterisk.svg": "asterisk.svg",
    "bandwidth_monitor.svg": "chart-line.svg",
    "check.svg": "check.svg",
    "close.svg": "x.svg",
    "control.svg": "sliders-horizontal.svg",
    "default.svg": "package.svg",
    "delete.svg": "trash-2.svg",
    "edit.svg": "pencil.svg",
    "docker.svg": "container.svg",
    "heart.svg": "heart.svg",
    "hello-world.svg": "globe.svg",
    "help.svg": "circle-question-mark.svg",
    "loading.svg": "loader.svg",
    "logout.svg": "log-out.svg",
    "menu.svg": "menu.svg",
    "nas.svg": "hard-drive.svg",
    "network.svg": "network.svg",
    "password.svg": "lock.svg",
    "ring.svg": "loader-circle.svg",
    "services.svg": "cog.svg",
    "statistics.svg": "chart-column.svg",
    "status.svg": "layout-dashboard.svg",
    "system.svg": "settings.svg",
    "transfer.svg": "arrow-left-right.svg",
    "user.svg": "user.svg",
    "vpn.svg": "shield.svg",
}


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def generate(tarball: Path) -> None:
    raw = tarball.read_bytes()
    actual = sha256_bytes(raw)
    if actual != TARBALL_SHA256:
        raise ValueError(f"lucide-static-1.98.0.tgz SHA-256 mismatch: {actual}")

    out_dir = ROOT / "branding/argon-icons"
    out_dir.mkdir(parents=True, exist_ok=True)
    hashes = {}
    with tarfile.open(tarball, "r:gz") as tf:
        lic_bytes = tf.extractfile("package/LICENSE").read().replace(b"\r\n", b"\n")
        lic_path = ROOT / "licenses/Lucide-ISC-MIT.txt"
        lic_path.write_bytes(lic_bytes)
        for argon_name, lucide_name in sorted(ICON_MAP.items()):
            svg = tf.extractfile(f"package/icons/{lucide_name}").read().replace(b"\r\n", b"\n")
            if not svg.endswith(b"\n"):
                svg += b"\n"
            dest = out_dir / argon_name
            dest.write_bytes(svg)
            hashes[argon_name] = sha256_bytes(svg)

    print(f"Extracted {len(hashes)} Lucide SVGs to {out_dir}")
    print(f"Lucide LICENSE sha256: {sha256_bytes(lic_bytes)}")
    for k, v in sorted(hashes.items()):
        print(f'    "{k}": "{v}",')


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: generate-argon-icons.py path/to/lucide-static-1.98.0.tgz")
    generate(Path(sys.argv[1]))
