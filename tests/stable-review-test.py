# SPDX-License-Identifier: GPL-2.0-only
import io
import json
from pathlib import Path
import runpy
import tarfile
import tempfile
import unittest

mod = runpy.run_path(str(Path(__file__).resolve().parents[1] / "scripts/stable-review.py"))
digest = mod["digest"]


class StableReview(unittest.TestCase):
    def test_build_and_review(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for d in ("docs", "config", "build"):
                (root / d).mkdir()
            build = root / "build"
            image = build / "fixture.bin"
            image.write_bytes(b"fixture")
            info = dict(version="1.0.0", openwrt_release="25.12.7", architecture="mipsel_24kc",
                        git_commit="a"*40, device_profile="tozed_zlt-s12-pro",
                        sysupgrade_file=image.name, sysupgrade_sha256=digest(image))
            (build / "build-info.json").write_text(json.dumps(info))
            for name in ("sdk-source.tar.gz", "corresponding-source.tar.gz"):
                (build / name).write_bytes(b"source")
            rows = [dict(name=f"pkg{i}", version="1", license="MIT", reviewed=True,
                         source={"src": "a"*64}, notices={"notice": "b"*64},
                         decision="approved", firmware_sha256=digest(image)) for i in range(199)]
            (build / "package-manifest.txt").write_text("".join(r["name"]+" - 1\n" for r in rows))
            cfg = dict(commit=info["git_commit"], firmware_sha256=digest(image), package_count=199,
                       pins={"build/"+p.name: digest(p) for p in build.iterdir()})
            def run():
                f = root / "docs/STABLE_SOURCE_REVIEW.json"
                f.write_text(json.dumps(rows))
                cfg["review_sha256"] = digest(f)
                (root / "config/stable-inputs.json").write_text(json.dumps(cfg))
                mod["verify"](build, root)
            run()
            for key, value in [("license", "pending"), ("source", {}), ("notices", {}),
                               ("reviewed", False), ("decision", "hold"), ("firmware_sha256", "b"*64)]:
                old = rows[-1][key]
                rows[-1][key] = value
                with self.assertRaises(ValueError):
                    run()
                rows[-1][key] = old
            image.write_bytes(b"changed")
            with self.assertRaises(ValueError):
                run()

    def test_snapshot(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            (root / "config").mkdir()
            baseline = root / "baseline.tar.gz"
            files = ["downloads/ca-certificates_20261130.tar.xz"]
            for part in ("target", "archive", "feed"):
                for f in ("sha256sums", "sha256sums.asc", "feeds.buildinfo" if part == "target" else "feeds.conf"):
                    files.append(f"signed-release-evidence/{part}/{f}")
            def run(names):
                with tarfile.open(baseline, "w:gz") as t:
                    for name in names:
                        member = tarfile.TarInfo("sources/" + name)
                        member.size = 1
                        t.addfile(member, io.BytesIO(b"x"))
                cfg = dict(pins={"baseline.tar.gz": digest(baseline)})
                (root / "config/stable-inputs.json").write_text(json.dumps(cfg))
                mod["stage"](root, root)
            run(files)
            for bad in (files[:-1], files + ["../bad"], files + files[:1]):
                with self.assertRaises(ValueError):
                    run(bad)


if __name__ == "__main__":
    unittest.main()
