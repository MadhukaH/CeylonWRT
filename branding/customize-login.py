#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Customize the verified Argon login templates without changing authentication."""
import pathlib
import re
import sys


def replace_once(text, old, new):
    if text.count(old) != 1:
        raise ValueError("Unexpected Argon template content")
    return text.replace(old, new, 1)


def main():
    root = pathlib.Path(sys.argv[1]) / "usr/share/ucode/luci/template/themes/argon"
    login = root / "sysauth.ut"
    form = root / "login_form.ut"
    text = login.read_text(encoding="utf-8")
    text, count = re.subn(
        r"(?:let|const) logo_url = [^;]+;",
        'const logo_url = "/luci-static/techdisk/ceylonwrt-logo.png";',
        text,
    )
    if count != 1:
        raise ValueError("Unexpected Argon logo definition")
    text = replace_once(
        text,
        "{% include('themes/' + theme + '/login_background', { cfg: cfg }) %}",
        "",
    )
    text = replace_once(
        text,
        "<!-- Logo End -->",
        """<!-- Logo End -->
<p class="ceylon-login-eyebrow">{{ _('Router administration') }}</p>
<h1 class="ceylon-login-title">{{ _('Sign in') }}</h1>
<p class="ceylon-login-caption">{{ _('Access the router management console.') }}</p>""",
    )
    text = replace_once(
        text, 'data-fallback="{{ media }}/img/argon.svg"',
        'data-fallback="/luci-static/techdisk/ceylonwrt-icon.png"',
    )
    text = replace_once(text, 'class="icon" alt=""', 'class="icon" alt="CeylonWRT"')
    form_text = form.read_text(encoding="utf-8")
    if form_text.count('<label class="visually-hidden"') != 3:
        raise ValueError("Unexpected Argon authentication labels")
    form_text = form_text.replace(
        '<label class="visually-hidden"', '<label class="ceylon-field-label"'
    )
    form_text = replace_once(
        form_text, "placeholder=\"{{ entityencode(_('Password'), true) }}\"",
        "placeholder=\"{{ entityencode(_('Enter your password'), true) }}\"",
    )
    # Retain the upstream form, plugin fields, errors, and authentication scripts.
    login.write_text(text, encoding="utf-8", newline="\n")
    form.write_text(form_text, encoding="utf-8", newline="\n")


if __name__ == "__main__":
    try:
        main()
    except (ValueError, OSError, IndexError) as exc:
        sys.exit(str(exc))
