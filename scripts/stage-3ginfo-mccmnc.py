#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Replace legacy mccmnc.dat in luci-app-3ginfo-lite with Public Domain MBPI data."""
import hashlib
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
OLD_MCCMNC_SHA256 = "92a694a72d2751f9731c5b358860dadaa08d2ea4fc20c69d1f9ae5dcd215e151"
NEW_MCCMNC_SHA256 = "48e7a908ca6a1698e4643ccbed15229ee27d5ab23668b3a344c3f3722bc55cdc"
LICENSE_SHA256 = "4d6d71a16af9c8100f88c653443ac795494a9a00690394dffb2773dfb4bf3622"

REQUIRED_SL_ENTRIES = {
    "41301;Sri Lanka;Mobitel",
    "41302;Sri Lanka;Dialog",
    "41303;Sri Lanka;Hutch",
    "41304;Sri Lanka;Lanka Bell",
    "41305;Sri Lanka;Airtel",
    "41308;Sri Lanka;Hutch",
    "41309;Sri Lanka;Hutch",
    "41311;Sri Lanka;Dialog 4G",
    "41312;Sri Lanka;SLT 4G",
}


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def checked(path: Path, expected: str) -> bytes:
    if path.is_symlink() or not path.is_file():
        raise ValueError(f"Missing or unsafe file: {path}")
    data = path.read_bytes()
    actual = sha256_bytes(data)
    if actual != expected:
        raise ValueError(f"Digest mismatch for {path.name}: got {actual}, expected {expected}")
    return data


def stage(pkg_root: Path) -> None:
    target_dir = pkg_root / "luci-app-3ginfo-lite/root/usr/share/3ginfo-lite"
    if not target_dir.is_dir():
        raise ValueError(f"Unexpected 3ginfo-lite directory: {target_dir}")

    dest = target_dir / "mccmnc.dat"
    checked(dest, OLD_MCCMNC_SHA256)

    new_data = checked(ROOT / "branding/3ginfo/mccmnc.dat", NEW_MCCMNC_SHA256)
    lic_data = checked(ROOT / "licenses/MBPI-PublicDomain.txt", LICENSE_SHA256)

    lines = set(new_data.decode("utf-8").splitlines())
    missing_sl = sorted(REQUIRED_SL_ENTRIES - lines)
    if missing_sl:
        raise ValueError(f"Missing required Sri Lanka MCC/MNC entries: {missing_sl}")

    dest.write_bytes(new_data)
    (target_dir / "MCCMNC-LICENSE.txt").write_bytes(lic_data)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: stage-3ginfo-mccmnc.py THREEGINFO_SOURCE_DIR")
    stage(Path(sys.argv[1]))
    print("Staged Public Domain MBPI mccmnc.dat and license notice into luci-app-3ginfo-lite.")
