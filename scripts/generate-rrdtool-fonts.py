#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Generate deterministic Public Domain GD bitmap font tables for rrdtool 1.0.50.

Inputs:
  X.Org font-misc-misc-1.1.3.tar.xz
  URL: https://www.x.org/releases/individual/font/font-misc-misc-1.1.3.tar.xz
  License: Public Domain ("Public domain font. Share and enjoy.")

Outputs:
  patches/rrdtool1/misc-fixed-pd-fonts.json
  licenses/Xorg-misc-misc-PD.txt
"""
import hashlib
import json
from pathlib import Path
import sys
import tarfile

ROOT = Path(__file__).resolve().parents[1]
TARBALL_SHA256 = "79abe361f58bb21ade9f565898e486300ce1cc621d5285bec26e14b6a8618fed"

# Map all 5 gd1.3 bitmap font symbols to verified Public Domain X.Org misc-misc BDFs.
# SmallFont in rrd_graph.c uses gdFontSmall (6x12, matching LucidaNormal10 6x11 closely).
# LargeFont in rrd_graph.c uses gdFontMediumBold (7x13, exact match to LucidaBold12 7x13).
FONT_SPECS = [
    ("gdfontt.c", "gdFontTiny", "5x8.bdf", 5, 8),
    ("gdfonts.c", "gdFontSmall", "6x12.bdf", 6, 12),
    ("gdfontmb.c", "gdFontMediumBold", "7x13B.bdf", 7, 13),
    ("gdfontl.c", "gdFontLarge", "8x13.bdf", 8, 13),
    ("gdfontg.c", "gdFontGiant", "9x15B.bdf", 9, 15),
]


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def parse_bdf_iso8859_1(bdf_text: str, cell_w: int, cell_h: int) -> tuple[str, list[str]]:
    """Extract 256 glyphs (codepoints 0..255) rendered into a fixed (cell_w x cell_h) grid."""
    lines = bdf_text.splitlines()
    fbbx = fbby = fbbxoff = fbbyoff = None
    copyright_line = ""
    glyphs: dict[int, list[str]] = {}
    i = 0
    n = len(lines)
    while i < n:
        line = lines[i]
        if line.startswith("FONTBOUNDINGBOX "):
            parts = line.split()
            fbbx, fbby, fbbxoff, fbbyoff = map(int, parts[1:5])
        elif line.startswith("COPYRIGHT "):
            copyright_line = line[len("COPYRIGHT "):].strip().strip('"')
        elif line.startswith("STARTCHAR "):
            enc = None
            bbw = bbh = bbxoff = bbyoff = 0
            hex_rows: list[str] = []
            in_bitmap = False
            i += 1
            while i < n and not lines[i].startswith("ENDCHAR"):
                cur = lines[i]
                if cur.startswith("ENCODING "):
                    enc = int(cur.split()[1])
                elif cur.startswith("BBX "):
                    bbw, bbh, bbxoff, bbyoff = map(int, cur.split()[1:5])
                elif cur == "BITMAP":
                    in_bitmap = True
                elif in_bitmap and cur.strip():
                    hex_rows.append(cur.strip())
                i += 1
            if enc is not None and 0 <= enc < 256 and fbbx is not None:
                # Render glyph bitmap into fixed cell_w x cell_h grid
                grid = [[0] * cell_w for _ in range(cell_h)]
                # In BDF coordinates: baseline is at y = 0; font box spans [fbbyoff, fbbyoff + fbby)
                # Top of cell corresponds to y = fbbyoff + fbby - 1
                top_y = fbbyoff + fbby - 1
                left_x = fbbxoff
                for row_idx, hrow in enumerate(hex_rows):
                    val = int(hrow, 16)
                    total_bits = len(hrow) * 4
                    gy = top_y - (bbyoff + bbh - 1 - row_idx)
                    if 0 <= gy < cell_h:
                        for col_idx in range(bbw):
                            bit = (val >> (total_bits - 1 - col_idx)) & 1
                            gx = (bbxoff - left_x) + col_idx
                            if bit and 0 <= gx < cell_w:
                                grid[gy][gx] = 1
                # Pack cell_w * cell_h bits into compact hex string
                bits = "".join("1" if grid[r][c] else "0" for r in range(cell_h) for c in range(cell_w))
                pad = (-len(bits)) % 4
                hex_packed = f"{int(bits + '0' * pad, 2):0{(len(bits) + pad) // 4}x}"
                glyphs[enc] = hex_packed
        i += 1

    if "public domain" not in copyright_line.lower():
        raise ValueError(f"Unexpected BDF copyright (expected Public Domain): {copyright_line!r}")
    if (fbbx, fbby) != (cell_w, cell_h):
        raise ValueError(f"Unexpected FONTBOUNDINGBOX {(fbbx, fbby)} != {(cell_w, cell_h)}")

    empty = "0" * ((cell_w * cell_h + 3) // 4)
    return copyright_line, [glyphs.get(cp, empty) for cp in range(256)]


def generate(tarball: Path) -> None:
    raw = tarball.read_bytes()
    actual = sha256_bytes(raw)
    if actual != TARBALL_SHA256:
        raise ValueError(f"font-misc-misc-1.1.3.tar.xz SHA-256 mismatch: {actual}")

    fonts_out = {}
    with tarfile.open(tarball, "r:xz") as tf:
        copying = tf.extractfile("font-misc-misc-1.1.3/COPYING").read().decode("utf-8").strip()
        if "Public domain font." not in copying:
            raise ValueError(f"Unexpected COPYING text: {copying!r}")

        for c_file, sym, bdf_name, w, h in FONT_SPECS:
            bdf_bytes = tf.extractfile(f"font-misc-misc-1.1.3/{bdf_name}").read()
            copyright_line, packed = parse_bdf_iso8859_1(bdf_bytes.decode("utf-8"), w, h)
            fonts_out[c_file] = {
                "symbol": sym,
                "source_bdf": bdf_name,
                "source_bdf_sha256": sha256_bytes(bdf_bytes),
                "copyright": copyright_line,
                "nchars": 256,
                "offset": 0,
                "w": w,
                "h": h,
                "glyphs_hex": packed,
            }

    payload = {
        "source_archive": "font-misc-misc-1.1.3.tar.xz",
        "source_url": "https://www.x.org/releases/individual/font/font-misc-misc-1.1.3.tar.xz",
        "source_sha256": TARBALL_SHA256,
        "license": "Public Domain",
        "copying": copying,
        "fonts": fonts_out,
    }
    dest = ROOT / "patches/rrdtool1/misc-fixed-pd-fonts.json"
    dest.parent.mkdir(parents=True, exist_ok=True)
    dest.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8", newline="\n")

    lic = ROOT / "licenses/Xorg-misc-misc-PD.txt"
    lic.write_text(
        "X.Org Foundation font-misc-misc 1.1.3 (Public Domain Bitmap Fonts)\n"
        "Source: https://www.x.org/releases/individual/font/font-misc-misc-1.1.3.tar.xz\n"
        f"SHA-256: {TARBALL_SHA256}\n\n"
        "COPYING:\n"
        f"{copying}\n\n"
        "Used BDF files (all carrying Public Domain COPYRIGHT notices):\n"
        "- 5x8.bdf -> gdFontTiny (5x8)\n"
        "- 6x12.bdf -> gdFontSmall (6x12, rrd_graph SmallFont)\n"
        "- 7x13B.bdf -> gdFontMediumBold (7x13, rrd_graph LargeFont)\n"
        "- 8x13.bdf -> gdFontLarge (8x13)\n"
        "- 9x15B.bdf -> gdFontGiant (9x15)\n",
        encoding="utf-8",
        newline="\n",
    )
    print(f"Wrote {dest} ({dest.stat().st_size} bytes, sha256={sha256_bytes(dest.read_bytes())})")
    print(f"Wrote {lic} (sha256={sha256_bytes(lic.read_bytes())})")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: generate-rrdtool-fonts.py path/to/font-misc-misc-1.1.3.tar.xz")
    generate(Path(sys.argv[1]))
