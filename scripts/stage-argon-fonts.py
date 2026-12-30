"""Replace the two pinned upstream webfonts before packaging or source archiving."""
from hashlib import sha256
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
OLD = {
    "GoogleSans-Regular.woff2": "9f6445c6bd91325575450f32dd35f9af8e380269bf4d0fbf79a645ab3e24bfbd",
    "TypoGraphica.woff2": "b6d740a1f662d38df0300a8cfc337bca60a00bfe2c95f28ed81ceccae98d17f6",
}
NEW = {
    "CeylonText.woff2": "ed3659efbb80bc8355dd4c60cdf3e801a04b8bc94dd812ceb97907b73fd98626",
    "CeylonDisplay.woff2": "aec391a9aa1c82489af1a0bf26c898ab9989135bbd40ffe7eeb3bbdb35831904",
    "GoogleSans-OFL.txt": "54c290753de0b8a368e9438005a69b878596e24d902dbbc0ff300291d6db2389",
    "Montserrat-OFL.txt": "861d64229728cd65a98d119612c12769582574d1a092f0b63c8b0fd474e7065f",
}


def checked(path, digest):
    b = path.read_bytes()
    if path.is_symlink() or sha256(b).hexdigest() != digest:
        raise ValueError(f"Font input changed: {path.name}")
    return b


def stage(theme):
    fonts = theme / "htdocs/luci-static/argon/fonts"
    if fonts.resolve() != theme.resolve() / "htdocs/luci-static/argon/fonts":
        raise ValueError("Unexpected font directory")
    for name, digest in OLD.items():
        checked(fonts / name, digest)
    new = {k: checked(ROOT / ("licenses" if k.endswith(".txt") else "branding/fonts") / k, h)
           for k, h in NEW.items()}
    updates = {}
    for path in theme.rglob("*"):
        if path.suffix not in (".css", ".less") or path.is_symlink():
            continue
        original = path.read_bytes().decode()
        text = re.sub(r"local\('(?:Google Sans|GoogleSans-Regular|TypoGraphica)'\),\s*", "", original)
        text = text.replace("GoogleSans-Regular.woff2", "CeylonText.woff2")
        text = text.replace("TypoGraphica.woff2", "CeylonDisplay.woff2")
        text = text.replace("Google Sans", "Ceylon Text").replace("TypoGraphica", "Ceylon Display")
        if text != original:
            updates[path] = text.encode()
    for path in (theme / "less/fonts.less", fonts.parent / "css/base.css"):
        for name in ("CeylonText.woff2", "CeylonDisplay.woff2"):
            if updates[path].count(name.encode()) != 1:
                raise ValueError(f"Unexpected font reference in {path}")
    for path, data in updates.items():
        path.write_bytes(data)
    for name in OLD:
        (fonts / name).unlink()
    for name, data in new.items():
        (fonts / name).write_bytes(data)
    if set(theme.rglob("*.woff2")) != {fonts / k for k in NEW if k.endswith(".woff2")}:
        raise ValueError("Unexpected bundled webfont")


if __name__ == "__main__":
    stage(Path(sys.argv[1]))
