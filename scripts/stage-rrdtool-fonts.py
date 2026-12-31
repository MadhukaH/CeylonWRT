#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Replace all 8 Bigelow & Holmes Lucida arrays and 5 legacy gdfont arrays in rrdtool 1.0.50.

Verifies exact SHA-256 hashes of every removed legacy file and writes deterministic
Public Domain bitmap font C files derived from X.Org font-misc-misc 1.1.3.
"""
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
FONTS_JSON_SHA256 = "636de5e3cac03f33b51b46532ba002225d3bc79505f4dce1026ae870bcbe8028"
LICENSE_SHA256 = "130d46ca5c6d8d82196736a6067f91c36121c14cd8e4668a1c13104c88f6aa03"

OLD_LUCIDA = {
    "gdlucidab10.c": "8e0f4741957c0ebb083559de4461a54fb25f3e4023c0c99466287d4ac5177727",
    "gdlucidab10.h": "75fb9c543bccaffa41fc8673b6a366d0b3d7c8014ec3885848e4e75a609f8ff1",
    "gdlucidab12.c": "ac982dc436b1694e7cfaec0f72d50b93553feb5f312084c7b0a414bd8799171c",
    "gdlucidab12.h": "9965118e8b17114c4fb94603e32bc7588cfbbbd99c0fe161cefed4c84df06a08",
    "gdlucidab12l2.c": "75987a977189f12c78297bb5cdf73e001c8a75895ccfb0e727418cb563a4611e",
    "gdlucidab12l2.h": "7eb4a9ab3168b4b593aea652a953978f6ef68751bea9cefea9cb785894fb7d09",
    "gdlucidab14.c": "2b9764433e57504aaa9571ac8117c31dd1c76092c61d02fa95d077a658b8d9f2",
    "gdlucidab14.h": "dbbe88b6bfd747e040073d7e4338b0b66e2736893aa77bc2636d44c6a14f8bf3",
    "gdlucidan10.c": "d51228918b1ec1de2a763100dbab9e205262dd40ec6b336dd7ce645ab255ed7d",
    "gdlucidan10.h": "92a74671053d33f8a21ed362c49cdd079283afdfeae540ae2ec45c93ebf868ab",
    "gdlucidan10l2.c": "fe4bacc86ac68d9647e3d00f7d208205d9a574632b5ed1762a2be09d70b090a2",
    "gdlucidan10l2.h": "ad874ae058cb7a89b319dc4f11d104ad69d088a2afc219f9c63bdce32dd67ff2",
    "gdlucidan12.c": "9745f53596f014e8136b4d8955d6b66eafa34a20cb4a237b38d78b307cc16f3e",
    "gdlucidan12.h": "023dfa4ed11f4f9124ede657f9f2dae988f18984eba7cd8903046b0763fa9726",
    "gdlucidan14.c": "639357b748f510717547b4a699fe4f4053fee03fd5ef74b562f7845cb6af0931",
    "gdlucidan14.h": "e95b9b736f7b7f022a39bd15b78421ffd84c9b694efa161a0ca19b062129a35f",
}

OLD_GDFONT = {
    "gdfontg.c": "05a16d2ca6d9ddcafb258f95a7a118ef9a01200bac9a0f887cc85242c87801ca",
    "gdfontl.c": "b4096ad1dcfd380ad7545ac9a7cc2fad9fe21a92eebef41e8965450b383b76ee",
    "gdfontmb.c": "f1bc1c89d327e46cff18ef21afe699eb64d04396c721a6c1a756fd2e5ec98433",
    "gdfonts.c": "17eb00ae7205033fdaa8e7edf423d5c7af0441e380c8cb826996ebc969b128bc",
    "gdfontt.c": "235a70139d45a43194573dbaff112981bf9fe5560f715d71e21743f3d8562ebb",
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


def render_c_font(c_file: str, spec: dict) -> bytes:
    sym = spec["symbol"]
    w, h = spec["w"], spec["h"]
    total_bits = w * h
    header = c_file[:-2] + ".h"
    out = [
        "/*",
        f" * {c_file} - Public Domain bitmap font generated deterministically",
        f" * Source: X.Org font-misc-misc 1.1.3 ({spec['source_bdf']})",
        f" * BDF SHA-256: {spec['source_bdf_sha256']}",
        f" * License: {spec['copyright']}",
        " */",
        "",
        f'#include "{header}"',
        "",
        f"char {sym}Data[] = {{",
    ]
    for cp, hex_str in enumerate(spec["glyphs_hex"]):
        bit_str = f"{int(hex_str, 16):0{len(hex_str) * 4}b}"[:total_bits]
        out.append(f"/* Char {cp} */")
        for r in range(h):
            row = bit_str[r * w : (r + 1) * w]
            out.append(",".join(row) + ("" if (cp == 255 and r == h - 1) else ","))
    out.extend([
        "};",
        "",
        f"gdFont {sym}Rep = {{",
        f"\t{spec['nchars']},",
        f"\t{spec['offset']},",
        f"\t{w},",
        f"\t{h},",
        f"\t{sym}Data",
        "};",
        "",
        f"gdFontPtr {sym} = &{sym}Rep;",
        "",
    ])
    return ("\n".join(out)).encode("utf-8")


def stage(build_dir: Path, fonts_json: Path | None = None, license_file: Path | None = None) -> dict[str, str]:
    gd_dir = build_dir / "gd1.3"
    if not gd_dir.is_dir() or gd_dir.resolve() != build_dir.resolve() / "gd1.3":
        raise ValueError(f"Unexpected rrdtool gd1.3 directory: {gd_dir}")

    json_path = fonts_json or (ROOT / "patches/rrdtool1/misc-fixed-pd-fonts.json")
    lic_path = license_file or (ROOT / "licenses/Xorg-misc-misc-PD.txt")
    data = json.loads(checked(json_path, FONTS_JSON_SHA256).decode("utf-8"))
    lic_bytes = checked(lic_path, LICENSE_SHA256)

    # 1. Verify and delete all 16 Bigelow & Holmes Lucida files
    for name, digest in OLD_LUCIDA.items():
        target = gd_dir / name
        checked(target, digest)
        target.unlink()

    # 2. Verify and replace all 5 legacy gdfont*.c files with Public Domain bitmaps
    written = {}
    for name, digest in OLD_GDFONT.items():
        target = gd_dir / name
        checked(target, digest)
        rendered = render_c_font(name, data["fonts"][name])
        target.write_bytes(rendered)
        written[name] = sha256_bytes(rendered)

    # 3. Record Public Domain license alongside gd1.3
    (gd_dir / "Xorg-misc-misc-PD.txt").write_bytes(lic_bytes)

    # 4. Assert zero gdlucida* files remain
    leftover = sorted(p.name for p in gd_dir.glob("*lucida*"))
    if leftover:
        raise ValueError(f"Residual Lucida files remain: {leftover}")
    return written


if __name__ == "__main__":
    if len(sys.argv) < 2 or len(sys.argv) > 4:
        raise SystemExit("Usage: stage-rrdtool-fonts.py RRDTOOL_BUILD_DIR [FONTS_JSON] [LICENSE_TXT]")
    f_json = Path(sys.argv[2]) if len(sys.argv) >= 3 else None
    l_txt = Path(sys.argv[3]) if len(sys.argv) == 4 else None
    result = stage(Path(sys.argv[1]), f_json, l_txt)
    print("Staged Public Domain rrdtool1 bitmap fonts:", len(result))
