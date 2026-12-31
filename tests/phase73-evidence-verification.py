#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Phase 73 automated regression, evidence, and release-protection checks."""
import json
from pathlib import Path
import py_compile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class Phase73EvidenceVerificationTests(unittest.TestCase):
    def test_phase73_docs_exist_clean_lf_and_no_personal_paths(self):
        docs = [
            "docs/STABLE_CGI_IO_REVIEW.md",
            "docs/STABLE_MCCMNC_SL_REVIEW.md",
            "docs/STABLE_PHASE74_MIGRATION_PLAN.md",
            "docs/STABLE_TIER2_LICENSING_REVIEW.md",
            "docs/STABLE_TIER3_CONFIG_EVIDENCE.md",
        ]
        for rel in docs:
            p = ROOT / rel
            self.assertTrue(p.is_file(), f"Missing {rel}")
            raw = p.read_bytes()
            self.assertNotIn(b"\r", raw, f"CRLF found in {rel}")
            self.assertFalse(raw.startswith(b"\xef\xbb\xbf"), f"UTF-8 BOM in {rel}")
            txt = raw.decode("utf-8")
            self.assertNotIn("C:\\Users\\", txt, f"Personal path leaked in {rel}")
            self.assertGreater(len(txt.splitlines()), 30, f"Too short: {rel}")

    def test_cgi_io_remains_on_hold_and_does_not_inherit_rc21(self):
        txt = (ROOT / "docs/STABLE_CGI_IO_REVIEW.md").read_text(encoding="utf-8")
        self.assertIn("**`HOLD`**", txt)
        self.assertIn("not** automatically\n> inherited", txt.replace("never** automatically\n> inherited", "not** automatically\n> inherited"))
        self.assertIn("Maintainer risk acceptance is **not** a", txt)
        self.assertIn("#31846", txt)
        self.assertIn("#31853", txt)

    def test_release_gates_not_weakened_or_prematurely_migrated(self):
        inputs = json.loads((ROOT / "config/stable-inputs.json").read_text(encoding="utf-8"))
        clearance = json.loads((ROOT / "config/release-clearance.json").read_text(encoding="utf-8"))
        self.assertIsNone(inputs.get("manifest_sha256"), "manifest_sha256 must remain null until final bundle approval")
        self.assertNotEqual(clearance.get("release_tag"), "v1.0.0", "release-clearance must not be approved for v1.0.0 prematurely")
        self.assertNotEqual(clearance.get("reviewed_commit"), "7535470531997c8b42a291140c1c81e86fc1309c")

    def test_tier3_collector_script_compiles_and_is_lf(self):
        script = ROOT / "scripts/capture-tier3-evidence.py"
        raw = script.read_bytes()
        self.assertNotIn(b"\r", raw)
        py_compile.compile(str(script), doraise=True)

    def test_tier3_evidence_records_exact_vermagic_and_mips_render(self):
        txt = (ROOT / "docs/STABLE_TIER3_CONFIG_EVIDENCE.md").read_text(encoding="utf-8")
        self.assertIn("52927054466", txt)
        self.assertIn("056a353a2942e6b1168b526f60e3c1e1", txt)
        self.assertIn("492x175", txt)
        self.assertIn("allnoconfig_reproduced: false", txt)
        self.assertIn("exact_byte_match: false", txt)

    def test_tier2_review_covers_all_required_packages_honestly(self):
        txt = (ROOT / "docs/STABLE_TIER2_LICENSING_REVIEW.md").read_text(encoding="utf-8")
        for pkg in ("sms-tool", "mtd", "collectd", "flock", "firewall4", "libnl-tiny1", "netifd", "ubox", "luci-base", "cgi-io"):
            self.assertIn(f"`{pkg}`", txt, f"Missing Tier 2 review section for {pkg}")
        self.assertIn("37c770a6b86d", txt)  # netifd vrf.c upstream author header commit
        self.assertIn("RSA Data Security", txt)  # mtd md5.c compatibility finding


if __name__ == "__main__":
    unittest.main()
