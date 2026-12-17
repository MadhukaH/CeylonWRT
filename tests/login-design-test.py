#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
import pathlib
import subprocess
import sys
import tempfile
import unittest

HELPER = pathlib.Path(__file__).resolve().parents[1] / "branding/customize-login.py"
LOGIN = """{% include('themes/' + theme + '/login_background', { cfg: cfg }) %}
{% let logo_url = "/argon.svg"; %}
<img class="icon" alt="" data-fallback="{{ media }}/img/argon.svg">
<main class="login-container">
{% include('themes/' + theme + '/login_form') %}
"""


class LoginDesignTest(unittest.TestCase):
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
