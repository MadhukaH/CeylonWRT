"""Offline negative tests for the candidate evidence tools. No firmware needed."""
import base64
import hashlib
import json
from pathlib import Path
import runpy
import struct
import subprocess
import tempfile
import unittest

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
parse = runpy.run_path(str(SCRIPTS / "capture-build-evidence.py"))["installed"]
recover = runpy.run_path(str(SCRIPTS / "recover-phase70-config.py"))["recover"]


class EvidenceTests(unittest.TestCase):
    def test_installed(self):
        entry = "P:luci-base\nV:26.362.59581~231d1eb\nC:Q1" + "A" * 27 + "="
        self.assertEqual(parse(entry)["luci-base"]["V"], "26.362.59581~231d1eb")
        for invalid in (entry + "\n\n" + entry, entry.replace("luci-base", "../invalid"),
                        entry.replace("~", "/"), entry[:-2]):
            with self.assertRaises(ValueError):
                parse(invalid)

    def test_kernel_pin(self):
        with self.assertRaises(ValueError):
            recover(b"wrong index", b"ADBd")

    def test_apk(self):
        with tempfile.TemporaryDirectory() as work:
            root = Path(work)
            (root / "apks").mkdir()
            payload = b"test metadata"
            data = b"ADB.apk\0" + struct.pack("<I", len(payload) + 4) + payload + b"body"
            path = root / "apks/demo.apk"
            path.write_bytes(data)
            row = dict(P="demo", file=path.name, sha256=hashlib.sha256(data).hexdigest(),
                       C="Q1" + base64.b64encode(hashlib.sha256(payload).digest()[:20]).decode())

            def verify():
                (root / "packages.json").write_text(json.dumps([row]))
                return subprocess.run(["node", str(SCRIPTS / "check-build-apks.cjs"), work],
                                      capture_output=True).returncode

            self.assertEqual(verify(), 0)
            path.write_bytes(data + b"changed")
            self.assertNotEqual(verify(), 0)
            path.write_bytes(data)
            row["C"] = "Q1" + "A" * 27 + "="
            self.assertNotEqual(verify(), 0)


if __name__ == "__main__":
    unittest.main()
