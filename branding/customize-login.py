#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Keep the Argon login layout and form, with local CeylonWRT branding."""
import pathlib
import re
import sys


def replace_once(text, old, new):
    if text.count(old) != 1:
        raise ValueError("Unexpected Argon login template")
    return text.replace(old, new, 1)


def main():
    login = pathlib.Path(sys.argv[1]) / "usr/share/ucode/luci/template/themes/argon/sysauth.ut"
    text = login.read_text(encoding="utf-8")
    text, count = re.subn(
        r"(?:let|const) logo_url = [^;]+;",
        'const logo_url = "/luci-static/techdisk/ceylonwrt-logo.png";',
        text,
    )
    if count != 1:
        raise ValueError("Unexpected Argon logo definition")
    # The local background is supplied by the branded stylesheet.
    text = replace_once(text, "{% include('themes/' + theme + '/login_background', { cfg: cfg }) %}", "")
    text = replace_once(text, 'data-fallback="{{ media }}/img/argon.svg"',
                        'data-fallback="/luci-static/techdisk/ceylonwrt-icon.png"')
    text = replace_once(text, 'class="icon" alt=""', 'class="icon" alt="CeylonWRT"')
    text = replace_once(text, '<main class="login-container">',
                        '<main class="login-container" aria-label="CeylonWRT login">')
    login.write_text(text, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, IndexError) as exc:
        sys.exit(str(exc))
