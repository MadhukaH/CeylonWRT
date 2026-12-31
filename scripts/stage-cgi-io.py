#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Replace disputed cgi-io util.c, util.h, and CMakeLists.txt with CeylonWRT ISC sources.

Preserves verified ISC-licensed main.c and MIT-licensed multipart_parser.c/.h,
removes disputed upstream util.c, util.h, CMakeLists.txt, and tests/, and stages
the independently authored CeylonWRT ISC replacement files and notice texts.
"""
import hashlib
from pathlib import Path
import shutil
import sys

# Verified SHA-256 digests of retained ISC/MIT files from cgi-io 2026.07.21~31cb3c89
EXPECTED_MAIN_C_SHA256 = "71843b08873eb7f8dc05fa76888ea91e8e66e8d160babba57a0b7008e83bc190"
EXPECTED_MP_C_SHA256 = "9720f77f4ae6655388a9045d2c1b563afcf31c42dfc24310d9ff783d6f3016d61"
EXPECTED_MP_H_SHA256 = "31a8a7411b69e5147e1c52dc178d5c088a9cbc5a8ea9d9d80520401267fe5d4b"


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def stage(build_dir: Path, patch_dir: Path, notice_file: Path) -> None:
    for rel, expected in (
        ("main.c", EXPECTED_MAIN_C_SHA256),
        ("multipart_parser.c", EXPECTED_MP_C_SHA256),
        ("multipart_parser.h", EXPECTED_MP_H_SHA256),
    ):
        p = build_dir / rel
        if not p.is_file():
            raise ValueError(f"Missing expected upstream cgi-io file: {p}")
        actual = sha256_file(p)
        if actual != expected:
            raise ValueError(f"Unexpected SHA-256 for {rel}: {actual} != {expected}")

    # Remove disputed unmarked files and upstream test corpus completely
    for victim in ("util.c", "util.h", "CMakeLists.txt", ".gitlab-ci.yml", ".gitignore"):
        vp = build_dir / victim
        if vp.is_file():
            vp.unlink()
    tests_dir = build_dir / "tests"
    if tests_dir.is_dir():
        shutil.rmtree(tests_dir)

    # Install CeylonWRT independently authored ISC replacement sources
    for name in ("util.h", "util.c", "CMakeLists.txt"):
        src = patch_dir / name
        if not src.is_file():
            raise ValueError(f"Missing CeylonWRT replacement file: {src}")
        raw = src.read_bytes()
        if b"SPDX-License-Identifier: ISC" not in raw:
            raise ValueError(f"Missing ISC SPDX header in {src}")
        (build_dir / name).write_bytes(raw)

    if not notice_file.is_file():
        raise ValueError(f"Missing notice file: {notice_file}")
    (build_dir / "NOTICES.txt").write_bytes(notice_file.read_bytes())


if __name__ == "__main__":
    if len(sys.argv) != 4:
        raise SystemExit("Usage: stage-cgi-io.py CGI_IO_BUILD_DIR PATCH_DIR NOTICE_FILE")
    stage(Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3]))
    print("Staged clean-room ISC util.h, util.c, CMakeLists.txt and notices into cgi-io.")
