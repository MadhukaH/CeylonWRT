#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
import pathlib
import subprocess
import sys
import tempfile
import unittest

REPO = pathlib.Path(__file__).resolve().parents[1]
HELPER = REPO / "branding/customize-login.py"
LOGIN = """{% include('themes/' + theme + '/login_background', { cfg: cfg }) %}
{% let logo_url = "/argon.svg"; %}
<img class="icon" alt="" data-fallback="{{ media }}/img/argon.svg">
<!-- Logo End -->
"""
FORM = """<form method="post" action="{{ entityencode(http.getenv("REQUEST_URI"), true) }}">
<label class="visually-hidden">Username</label><input name="luci_username">
<label class="visually-hidden">Password</label><input name="luci_password" placeholder="{{ entityencode(_('Password'), true) }}">
<label class="visually-hidden">Plugin</label>{% if (auth_fields): %}{{ auth_message }}{% endif %}
</form>
"""


class LoginDesignTest(unittest.TestCase):
    def make_fixture(self, directory, form=FORM):
        root = pathlib.Path(directory) / "usr/share/ucode/luci/template/themes/argon"
        root.mkdir(parents=True)
        (root / "sysauth.ut").write_text(LOGIN, encoding="utf-8")
        (root / "login_form.ut").write_text(form, encoding="utf-8")
        return root

    def run_helper(self, directory):
        return subprocess.run(
            [sys.executable, str(HELPER), directory], capture_output=True, text=True
        )

    def test_design_preserves_authentication(self):
        with tempfile.TemporaryDirectory() as directory:
            root = self.make_fixture(directory)
            result = self.run_helper(directory)
            self.assertEqual(result.returncode, 0, result.stderr)
            login = (root / "sysauth.ut").read_text(encoding="utf-8")
            form = (root / "login_form.ut").read_text(encoding="utf-8")
            self.assertIn("ceylon-login-title", login)
            self.assertIn("ceylonwrt-logo.png", login)
            self.assertNotIn("login_background", login)
            self.assertEqual(form.count('class="ceylon-field-label"'), 3)
            for value in ("luci_username", "luci_password", "auth_fields", "auth_message", "REQUEST_URI"):
                self.assertIn(value, form)

    def test_unexpected_template_is_unchanged(self):
        with tempfile.TemporaryDirectory() as directory:
            root = self.make_fixture(directory, "unexpected form")
            result = self.run_helper(directory)
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual((root / "sysauth.ut").read_text(encoding="utf-8"), LOGIN)
            self.assertEqual((root / "login_form.ut").read_text(encoding="utf-8"), "unexpected form")


if __name__ == "__main__":
    unittest.main()
