#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Use the transparent CeylonWRT mark as Argon's default browser icon."""
import pathlib
import sys


def main():
    root = pathlib.Path(sys.argv[1])
    head = root / "usr/share/ucode/luci/template/themes/argon/head_meta.ut"
    ui = root / "www/luci-static/resources/argon/branding.js"
    template = head.read_text(encoding="utf-8")
    script = ui.read_text(encoding="utf-8")
    marker = '{% else %}\n<link rel="icon" type="image/x-icon" href="{{ media }}/favicon.ico">'
    start = template.find(marker)
    end = template.find("\n{% endif %}", start)
    old = "favicon: L.resource('../argon/icon/favicon-32x32.png')"
    if start < 0 or end < start or script.count(old) != 1:
        raise ValueError("Unexpected Argon icon templates")
    template = template[:start] + '''{% else %}
<link rel="icon" type="image/png" href="/luci-static/techdisk/ceylonwrt-icon.png">
<link rel="icon" type="image/svg+xml" href="/luci-static/techdisk/ceylonwrt-icon-dark.svg" media="(prefers-color-scheme: dark)">
<link rel="apple-touch-icon" href="/luci-static/techdisk/ceylonwrt-icon.png">''' + template[end:]
    script = script.replace(old, "favicon: '/luci-static/techdisk/ceylonwrt-icon.png'", 1)
    head.write_text(template, encoding="utf-8", newline="\n")
    ui.write_text(script, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, IndexError) as exc:
        sys.exit(str(exc))
