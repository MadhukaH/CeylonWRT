#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
import pathlib
import subprocess
import sys
import tempfile
import unittest

HELPER = pathlib.Path(__file__).resolve().parents[1] / "branding/customize-login.py"
ICON_HELPER = HELPER.with_name("customize-icons.py")
LOGIN = """{% include('themes/' + theme + '/login_background', { cfg: cfg }) %}
{% let logo_url = "/argon.svg"; %}
<img class="icon" alt="" data-fallback="{{ media }}/img/argon.svg">
<main class="login-container">
{% include('themes/' + theme + '/login_form') %}
"""


class LoginDesignTest(unittest.TestCase):
    def test_default_browser_icon_and_custom_override(self):
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory)
            head = root / "usr/share/ucode/luci/template/themes/argon/head_meta.ut"
            ui = root / "www/luci-static/resources/argon/branding.js"
            head.parent.mkdir(parents=True)
            ui.parent.mkdir(parents=True)
            head.write_text('''{% if (branding.favicon): %}
<link rel="icon" href="{{ branding.favicon }}">
{% else %}
<link rel="icon" type="image/x-icon" href="{{ media }}/favicon.ico">
<link rel="manifest" href="argon.json">
{% endif %}
''', encoding="utf-8")
            ui.write_text("favicon: L.resource('../argon/icon/favicon-32x32.png')", encoding="utf-8")
            subprocess.run([sys.executable, str(ICON_HELPER), directory], check=True)
            text = head.read_text(encoding="utf-8")
            self.assertIn("branding.favicon", text)
            self.assertIn("/luci-static/techdisk/ceylonwrt-icon.png", text)
            self.assertIn('media="(prefers-color-scheme: dark)"', text)
            self.assertIn("/luci-static/techdisk/ceylonwrt-icon-dark.svg", text)
            self.assertNotIn("argon.json", text)
            self.assertIn("/luci-static/techdisk/ceylonwrt-icon.png", ui.read_text(encoding="utf-8"))

    def test_only_branding_changes(self):
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory) / "usr/share/ucode/luci/template/themes/argon"
            root.mkdir(parents=True)
            login = root / "sysauth.ut"
            form = root / "login_form.ut"
            login.write_text(LOGIN, encoding="utf-8")
            form.write_text("original Argon authentication form", encoding="utf-8")
            subprocess.run([sys.executable, str(HELPER), directory], check=True)
            text = login.read_text(encoding="utf-8")
            self.assertIn("ceylonwrt-logo.png", text)
            self.assertIn("ceylonwrt-icon.png", text)
            self.assertIn("login_form", text)
            self.assertIn('aria-label="CeylonWRT login"', text)
            self.assertNotIn("login_background", text)
            self.assertNotIn("ceylon-login-title", text)
            self.assertEqual(form.read_text(encoding="utf-8"), "original Argon authentication form")

    def test_unexpected_template_fails_without_writing(self):
        with tempfile.TemporaryDirectory() as directory:
            root = pathlib.Path(directory) / "usr/share/ucode/luci/template/themes/argon"
            root.mkdir(parents=True)
            login = root / "sysauth.ut"
            login.write_text("unexpected template", encoding="utf-8")
            result = subprocess.run([sys.executable, str(HELPER), directory], capture_output=True)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(login.read_text(encoding="utf-8"), "unexpected template")


if __name__ == "__main__":
    unittest.main()
