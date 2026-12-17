#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Regenerate the transparent wordmark for dark Argon panels using Pillow."""
from pathlib import Path
from PIL import Image

assets = Path(__file__).resolve().parents[1] / "files/www/luci-static/techdisk"
image = Image.open(assets / "ceylonwrt-logo.png").convert("RGBA")
pixels = []
for r, g, b, a in image.getdata():
    gold = max(0.0, min(1.0, (r - b + 20) / 100))
    light = (228, 237, 245)
    pixels.append(tuple(round(light[i] * (1 - gold) + c * gold)
                        for i, c in enumerate((r, g, b))) + (a,))
image.putdata(pixels)
image.save(assets / "ceylonwrt-logo-on-dark.png", optimize=True)
