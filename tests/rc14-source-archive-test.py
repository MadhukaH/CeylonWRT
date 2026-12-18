#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
import importlib.util
from pathlib import Path
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("assembler", ROOT / "scripts/assemble-rc14-release-source.py")
assembler = importlib.util.module_from_spec(spec)
spec.loader.exec_module(assembler)


class ArchiveTest(unittest.TestCase):
    def test_archive_ignores_host_line_ending_settings(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp)
            repo = root / "repo"
            repo.mkdir()
            def git(*args):
                return subprocess.run(["git", "-C", str(repo), *args], check=True,
                                      stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True).stdout.strip()
            git("init", "-q")
            git("config", "core.autocrlf", "false")
            (repo / "package").mkdir()
            (repo / "package/Makefile").write_bytes(b"one\ntwo\n")
            (repo / "LICENSE").write_bytes(b"license\n")
            git("add", ".")
            git("-c", "user.name=Test", "-c", "user.email=test@example.invalid", "commit", "-qm", "fixture")
            revision = git("rev-parse", "HEAD")
            first, second = root / "first.tar", root / "second.tar"
            assembler.archive(repo, revision, ["package"], first)
            git("config", "core.autocrlf", "true")
            assembler.archive(repo, revision, ["package"], second)
            self.assertEqual(assembler.digest(first), assembler.digest(second))


if __name__ == "__main__":
    unittest.main()
