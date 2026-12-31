#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Positive and negative regression tests for Phase 72 rights remediations & 18-APK SDK binding."""
import hashlib
import json
from pathlib import Path
import runpy
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"

rrd_mod = runpy.run_path(str(SCRIPTS / "stage-rrdtool-fonts.py"))
argon_mod = runpy.run_path(str(SCRIPTS / "stage-argon-icons.py"))
mcc_mod = runpy.run_path(str(SCRIPTS / "stage-3ginfo-mccmnc.py"))
bind_mod = runpy.run_path(str(SCRIPTS / "bind-sdk-versions.py"))


class Phase72RemediationTests(unittest.TestCase):
    def test_rrdtool_font_assets_and_negative_gates(self):
        fonts_json = ROOT / "patches/rrdtool1/misc-fixed-pd-fonts.json"
        lic = ROOT / "licenses/Xorg-misc-misc-PD.txt"
        patch = ROOT / "patches/rrdtool1/900-remove-lucida-fonts.patch"
        self.assertEqual(hashlib.sha256(fonts_json.read_bytes()).hexdigest(), rrd_mod["FONTS_JSON_SHA256"])
        self.assertEqual(hashlib.sha256(lic.read_bytes()).hexdigest(), rrd_mod["LICENSE_SHA256"])
        self.assertTrue(patch.is_file() and "gdlucidab12" in patch.read_text(encoding="utf-8"))

        data = json.loads(fonts_json.read_text(encoding="utf-8"))
        self.assertEqual(sorted(data["fonts"].keys()), sorted(rrd_mod["OLD_GDFONT"].keys()))
        for c_file, spec in data["fonts"].items():
            self.assertIn("public domain", spec["copyright"].lower())
            self.assertEqual(len(spec["glyphs_hex"]), 256)
            rendered = rrd_mod["render_c_font"](c_file, spec)
            self.assertIn(f"gdFontPtr {spec['symbol']}".encode(), rendered)
            self.assertNotIn(b"Bigelow", rendered)

        # Negative test: staging must fail if legacy Lucida files do not match expected hashes
        with tempfile.TemporaryDirectory() as tmp:
            gd = Path(tmp) / "gd1.3"
            gd.mkdir()
            (gd / "gdlucidab10.c").write_bytes(b"tampered")
            with self.assertRaises(ValueError):
                rrd_mod["stage"](Path(tmp))

    def test_argon_icons_and_negative_gates(self):
        icons_dir = ROOT / "branding/argon-icons"
        lic = ROOT / "licenses/Lucide-ISC-MIT.txt"
        self.assertEqual(len(argon_mod["OLD_ICONS"]), 26)
        self.assertEqual(len(argon_mod["NEW_ICONS"]), 26)
        self.assertEqual(hashlib.sha256(lic.read_bytes()).hexdigest(), argon_mod["LICENSE_SHA256"])
        old_digests = set(argon_mod["OLD_ICONS"].values())
        for name, (_, expected_sha) in argon_mod["NEW_ICONS"].items():
            raw = (icons_dir / name).read_bytes()
            actual = hashlib.sha256(raw).hexdigest()
            self.assertEqual(actual, expected_sha, name)
            self.assertNotIn(actual, old_digests)
            self.assertIn(b'viewBox="0 0 24 24"', raw)

        # Negative test: staging must reject mismatched legacy icon input
        with tempfile.TemporaryDirectory() as tmp:
            ic = Path(tmp) / "htdocs/luci-static/argon/icon"
            ic.mkdir(parents=True)
            for name in argon_mod["OLD_ICONS"]:
                (ic / name).write_bytes(b"<svg/>")
            with self.assertRaises(ValueError):
                argon_mod["stage"](Path(tmp))

    def test_3ginfo_mccmnc_and_negative_gates(self):
        dat = ROOT / "branding/3ginfo/mccmnc.dat"
        lic = ROOT / "licenses/MBPI-PublicDomain.txt"
        self.assertEqual(hashlib.sha256(dat.read_bytes()).hexdigest(), mcc_mod["NEW_MCCMNC_SHA256"])
        self.assertEqual(hashlib.sha256(lic.read_bytes()).hexdigest(), mcc_mod["LICENSE_SHA256"])
        lines = dat.read_text(encoding="utf-8").splitlines()
        self.assertGreaterEqual(len(lines), 800)
        for line in lines:
            parts = line.split(";")
            self.assertEqual(len(parts), 3, line)
            self.assertTrue(parts[0].isdigit() and len(parts[0]) in (5, 6), line)
            self.assertTrue(parts[1] and parts[2], line)
        self.assertTrue(mcc_mod["REQUIRED_SL_ENTRIES"].issubset(set(lines)))

        # Negative test: staging must reject unexpected upstream mccmnc.dat hash
        with tempfile.TemporaryDirectory() as tmp:
            d = Path(tmp) / "luci-app-3ginfo-lite/root/usr/share/3ginfo-lite"
            d.mkdir(parents=True)
            (d / "mccmnc.dat").write_bytes(b"unexpected")
            with self.assertRaises(ValueError):
                mcc_mod["stage"](Path(tmp))

    def test_sdk_version_binding_20_packages(self):
        pkg_file = ROOT / "config/packages.txt"
        request = " ".join(
            line.strip() for line in pkg_file.read_text(encoding="utf-8").splitlines()
            if line.strip() and not line.strip().startswith("#")
        )
        sdk_apks = [
            "cgi-io-2026.07.21~31cb3c89-r2.apk",
            "collectd-5.12.3-r1.apk",
            "collectd-mod-cpu-5.12.3-r1.apk",
            "collectd-mod-interface-5.12.3-r1.apk",
            "collectd-mod-iwinfo-5.12.3-r1.apk",
            "collectd-mod-load-5.12.3-r1.apk",
            "collectd-mod-memory-5.12.3-r1.apk",
            "collectd-mod-network-5.12.3-r1.apk",
            "collectd-mod-rrdtool-5.12.3-r1.apk",
            "collectd-mod-uptime-5.12.3-r1.apk",
            "librrd1-1.0.50-r8.apk",
            "luci-app-3ginfo-lite-1.0.76-r20250609.apk",
            "luci-app-argon-config-3.2.2-r20261214.apk",
            "luci-app-atcommands-1.0.9-r20241111.apk",
            "luci-app-modemband-1.0.31-r20260215.apk",
            "luci-theme-argon-3.2.2-r20261214.apk",
            "mtd-28.apk",
            "rrdtool1-1.0.50-r8.apk",
            "techdisk-lte-band-manager-1.0.0-r2.apk",
            "ttyd-1.7.7-r2.apk",
        ]
        self.assertEqual(len(sdk_apks), 20)
        stock_mk = "foo := $(pkg_name)$(call GetABISuffix,$(pkg_name))$(pkg_ver)\n"

        # Positive test: all 20 SDK packages bind cleanly
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            sdk = t / "sdk"
            sdk.mkdir()
            for fn in sdk_apks:
                (sdk / fn).write_bytes(b"ADBd")
            mk = t / "Makefile"
            mk.write_text(stock_mk, encoding="utf-8")
            bind_mod["bind"](mk, sdk, request)
            out = mk.read_text(encoding="utf-8")
            self.assertIn("CEYLON_PIN_librrd1:==1.0.50-r8\n", out)
            self.assertIn("CEYLON_PIN_rrdtool1:==1.0.50-r8\n", out)
            self.assertIn("CEYLON_PIN_collectd:==5.12.3-r1\n", out)
            self.assertIn("CEYLON_PIN_cgi-io:==2026.07.21~31cb3c89-r2\n", out)
            self.assertIn("CEYLON_PIN_mtd:==28\n", out)

            # Negative test 1: wrong rrdtool1 feed version (r7) must be rejected
            (sdk / "rrdtool1-1.0.50-r8.apk").unlink()
            (sdk / "rrdtool1-1.0.50-r7.apk").write_bytes(b"ADBd")
            mk.write_text(stock_mk, encoding="utf-8")
            with self.assertRaises(ValueError):
                bind_mod["bind"](mk, sdk, request)

            # Negative test 2: upstream cgi-io (r1) substitution must be rejected
            (sdk / "rrdtool1-1.0.50-r7.apk").unlink()
            (sdk / "rrdtool1-1.0.50-r8.apk").write_bytes(b"ADBd")
            (sdk / "cgi-io-2026.07.21~31cb3c89-r2.apk").unlink()
            (sdk / "cgi-io-2026.07.21~31cb3c89-r1.apk").write_bytes(b"ADBd")
            mk.write_text(stock_mk, encoding="utf-8")
            with self.assertRaises(ValueError):
                bind_mod["bind"](mk, sdk, request)

            # Negative test 3: upstream mtd (27) substitution must be rejected
            (sdk / "cgi-io-2026.07.21~31cb3c89-r1.apk").unlink()
            (sdk / "cgi-io-2026.07.21~31cb3c89-r2.apk").write_bytes(b"ADBd")
            (sdk / "mtd-28.apk").unlink()
            (sdk / "mtd-27.apk").write_bytes(b"ADBd")
            mk.write_text(stock_mk, encoding="utf-8")
            with self.assertRaises(ValueError):
                bind_mod["bind"](mk, sdk, request)

            # Negative test 4: missing SDK package (19 instead of 20) must be rejected
            (sdk / "mtd-27.apk").unlink()
            mk.write_text(stock_mk, encoding="utf-8")
            with self.assertRaises(ValueError):
                bind_mod["bind"](mk, sdk, request)


if __name__ == "__main__":
    unittest.main()
