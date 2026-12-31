"""Bind each selected SDK package to its built version in the disposable ImageBuilder."""
from pathlib import Path
import re
import sys


def bind(makefile, sdk, request):
    packages = request.split()
    pins = {}
    for path in sorted(sdk.glob("*.apk")):
        names = [n for n in packages if not n.startswith("-") and path.name.startswith(n + "-")
                 and re.fullmatch(r"[0-9][0-9a-zA-Z.~+_]*(-r[0-9]+)?", path.stem[len(n) + 1:])]
        if len(names) != 1 or names[0] in pins:
            raise ValueError(f"Unexpected SDK filename: {path.name}")
        name = names[0]
        pins[name] = path.stem[len(name) + 1:]
    if (len(pins) != 20 or pins.get("collectd") != "5.12.3-r1"
            or pins.get("librrd1") != "1.0.50-r8" or pins.get("rrdtool1") != "1.0.50-r8"
            or pins.get("cgi-io") != "2026.07.21~31cb3c89-r2" or pins.get("mtd") != "28"):
        raise ValueError("Unexpected SDK selection")
    # The 25.12.7 FormatPackages loop retains pkg_ver across unversioned entries.
    # Apply the version after ABI formatting instead, leaving the stock loop intact.
    original = "$(pkg_name)$(call GetABISuffix,$(pkg_name))$(pkg_ver)"
    revised = "$(pkg_name)$(call GetABISuffix,$(pkg_name))$(or $(CEYLON_PIN_$(pkg_name)),$(pkg_ver))"
    text = makefile.read_text()
    if text.count(original) != 1 or "CEYLON_PIN_" in text:
        raise ValueError("Unexpected ImageBuilder FormatPackages implementation")
    assignments = "".join(f"CEYLON_PIN_{name}:=={ver}\n" for name, ver in pins.items())
    makefile.write_text(assignments + text.replace(original, revised))


if __name__ == "__main__":
    bind(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3])
