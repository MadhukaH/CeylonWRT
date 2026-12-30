"""Regenerate the small, offline OFL fonts with FontTools 4.69.1 and Brotli 1.2.1."""
import hashlib
from pathlib import Path
import sys

from fontTools import subset
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

ROOT = Path(__file__).resolve().parents[1]
FONTS = [
    ("googlesans", "Ceylon Text", 400, "d0a87d835a944b8b40d0e82a5651bb59ab97b936a2aeed5946eb57e7b2a3a90a"),
    ("montserrat", "Ceylon Display", 700, "0f7b311b2f3279e4eef9b2f968bcdbab6e28f4daeb1f049f4f278a902bcd82f7"),
]


def generate(folder):
    out = ROOT / "branding/fonts"
    out.mkdir(exist_ok=True)
    for source, family, weight, digest in FONTS:
        path = folder / (source + ".ttf")
        if hashlib.sha256(path.read_bytes()).hexdigest() != digest:
            raise ValueError(source)
        face = TTFont(path, recalcTimestamp=False)
        if "SIL Open Font License" not in face["name"].getDebugName(13):
            raise ValueError("Expected OFL")
        axes = {a.axisTag: a.defaultValue for a in face["fvar"].axes}
        axes["wght"] = weight
        face = instantiateVariableFont(face, axes, inplace=True)
        opts = subset.Options()
        opts.name_IDs = [0, 1, 2, 3, 4, 5, 6, 13, 14]
        sub = subset.Subsetter(options=opts)
        sub.populate(unicodes=list(range(32, 384)) + list(range(0x2000, 0x2070)) +
                     [0x20ac, 0x2122, 0x2212, 0x2190, 0x2192])
        sub.subset(face)
        stem = family.replace(" ", "")
        style = "Bold" if weight == 700 else "Regular"
        names = {1: family, 2: style, 3: stem + "-" + style + "-1",
                 4: family + " " + style, 6: stem + "-" + style}
        for entry in face["name"].names:
            if entry.nameID in names:
                entry.string = names[entry.nameID].encode(entry.getEncoding())
        face.flavor = "woff2"
        face.save(out / (stem + ".woff2"))


if __name__ == "__main__":
    generate(Path(sys.argv[1]))
