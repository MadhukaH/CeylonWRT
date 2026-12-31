# RRDTool 1.0.50 Public Domain Bitmap Fonts

CeylonWRT retains `luci-app-statistics`, `collectd`, `librrd1`, and `rrdtool1`
while removing all eight Bigelow & Holmes LucidaTypewriter bitmap arrays and
replacing all five legacy 1998 Czech ISO-8859-2 `gdfont*.c` bitmap arrays
inside `rrdtool-1.0.50/gd1.3/`.

## Provenance and License

- **Replacement Source:** X.Org Foundation `font-misc-misc-1.1.3.tar.xz`
- **Source URL:** `https://www.x.org/releases/individual/font/font-misc-misc-1.1.3.tar.xz`
- **Archive SHA-256:** `79abe361f58bb21ade9f565898e486300ce1cc621d5285bec26e14b6a8618fed`
- **License:** Public Domain (`"Public domain font. Share and enjoy."` in `COPYING` and every used BDF `COPYRIGHT` header; see `licenses/Xorg-misc-misc-PD.txt`).

## Font Mapping

| `gd1.3` File | C Symbol | Replacement BDF | Dimensions | Role |
|---|---|---|---|---|
| `gdfontt.c` | `gdFontTiny` | `5x8.bdf` | 5x8 | `gd1.3` ABI compatibility |
| `gdfonts.c` | `gdFontSmall` | `6x12.bdf` | 6x12 | `rrd_graph.c` `SmallFont` (replaces `gdLucidaNormal10`, 6x11) |
| `gdfontmb.c` | `gdFontMediumBold` | `7x13B.bdf` | 7x13 | `rrd_graph.c` `LargeFont` (replaces `gdLucidaBold12`, 7x13) |
| `gdfontl.c` | `gdFontLarge` | `8x13.bdf` | 8x13 | `gd1.3` ABI compatibility |
| `gdfontg.c` | `gdFontGiant` | `9x15B.bdf` | 9x15 | `gd1.3` ABI compatibility |

All 16 `gd1.3/gdlucida*.c` and `gd1.3/gdlucida*.h` files are hash-verified and
deleted before compilation (`scripts/stage-rrdtool-fonts.py`) and removed from
`gd1.3/Makefile.am`, `gd1.3/Makefile.in`, and `src/rrd_graph.c`
(`patches/rrdtool1/900-remove-lucida-fonts.patch`). The resulting SDK packages
are version-pinned as `librrd1=1.0.50-r8` and `rrdtool1=1.0.50-r8`.

## Reproduction

```bash
python3 scripts/generate-rrdtool-fonts.py /path/to/font-misc-misc-1.1.3.tar.xz
```
