# SPDX-License-Identifier: GPL-2.0-only
"""Validate stable build and stage only fixed names from reviewed signed snapshots."""
import hashlib
import json
from pathlib import Path
import re
import shutil
import sys
import tarfile

ROOT = Path(__file__).resolve().parents[1]


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def verify(build, root=ROOT):
    cfg = json.loads((root / "config/stable-inputs.json").read_text())
    info = json.loads((build / "build-info.json").read_text())
    check(info["version"] == "1.0.0" and info["openwrt_release"] == "25.12.7"
          and info["device_profile"] == "tozed_zlt-s12-pro"
          and info["architecture"] == "mipsel_24kc", "Wrong stable candidate")
    check(info["git_commit"] == cfg["commit"] and re.fullmatch("[a-f0-9]{40}", cfg["commit"]), "Commit")
    image, = build.glob("*.bin")
    check(image.name == info["sysupgrade_file"] and image.stat().st_size > 0 and
          digest(image) == cfg["firmware_sha256"] == info["sysupgrade_sha256"], "Firmware")
    for name in ("build-info.json", "sdk-source.tar.gz", "corresponding-source.tar.gz", "package-manifest.txt"):
        check(digest(build / name) == cfg["pins"]["build/" + name], name)
    lines = (build / "package-manifest.txt").read_text().splitlines()
    packages = dict(line.split(" - ", 1) for line in lines)
    review = root / "docs/STABLE_SOURCE_REVIEW.json"
    check(digest(review) == cfg["review_sha256"], "Unreviewed mapping")
    rows = json.loads(review.read_text())
    check(len(lines) == len(packages) == cfg["package_count"] == len(rows) == 199, "Count")
    for row in rows:
        check(packages.pop(row["name"]) == row["version"] and
              row["firmware_sha256"] == cfg["firmware_sha256"], "Package mismatch")
        check(row["reviewed"] is True and row["decision"] == "approved", "Rights pending")
        for key in ("license", "decision"):
            value = row[key]
            check(isinstance(value, str) and value.strip() and value.lower().strip() not in
                  {"unknown", "pending", "hold", "noassertion", "none"}, key)
        for key in ("source", "notices"):
            paths = row[key]
            check(isinstance(paths, dict) and paths, key)
            for path, sha in paths.items():
                check(path and not path.startswith("/") and ".." not in path.split("/") and
                      re.fullmatch("[a-f0-9]{64}", sha), key)
    check(not packages, "Missing review")


def stage(work, root=ROOT):
    cfg = json.loads((root / "config/stable-inputs.json").read_text())
    if cfg.get("evidence_schema") == "v2-two-snapshot":
        evid = work / "evidence"
        check(evid.is_dir(), "Missing build-evidence directory")
        manifest_path = evid / "EVIDENCE.sha256"
        check(manifest_path.is_file() and digest(manifest_path) == cfg["pins"]["evidence/EVIDENCE.sha256"],
              "Evidence manifest mismatch")
        seen = set()
        for line in manifest_path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            m = re.fullmatch(r"([a-f0-9]{64})  (.+)", line)
            check(m is not None, "Invalid evidence checksum line")
            expected, rel = m.group(1), m.group(2)
            check(rel not in seen and not rel.startswith("/") and ".." not in rel.split("/"), "Unsafe evidence path")
            seen.add(rel)
            target_file = evid / rel
            check(target_file.is_file() and not target_file.is_symlink() and digest(target_file) == expected,
                  "Tampered evidence file: " + rel)
        required = {
            "target/sha256sums", "target/sha256sums.asc", "target/feeds.buildinfo",
            "target/config.buildinfo", "target/version.buildinfo",
            "feed/sha256sums", "feed/sha256sums.asc", "feed/feeds.conf",
            "packages.json", "signed-index.json",
        }
        check(required.issubset(seen), "Incomplete two-snapshot signed evidence")
        for key in ("target/sha256sums", "target/sha256sums.asc", "target/feeds.buildinfo",
                    "feed/sha256sums", "feed/sha256sums.asc", "feed/feeds.conf"):
            pin_key = "evidence/" + key
            if pin_key in cfg["pins"]:
                check(digest(evid / key) == cfg["pins"][pin_key], pin_key)
        for folder in ("target", "feed"):
            dst = work / folder
            if dst.exists():
                shutil.rmtree(dst)
            shutil.copytree(evid / folder, dst)
        for fn in ("sha256sums", "sha256sums.asc", "feeds.conf"):
            shutil.copyfile(evid / "feed" / fn, work / fn)
        return

    baseline = work / "baseline.tar.gz"
    check(digest(baseline) == cfg["pins"]["baseline.tar.gz"], "Baseline mismatch")
    names = {"sources/downloads/ca-certificates_20261130.tar.xz": "ca-certificates_20261130.tar.xz"}
    for folder in ("target", "feed", "archive"):
        for f in ("sha256sums", "sha256sums.asc", "feeds.buildinfo" if folder == "target" else "feeds.conf"):
            names["sources/signed-release-evidence/" + folder + "/" + f] = folder + "/" + f
    seen = set()
    with tarfile.open(baseline, "r|gz") as src:
        for member in src:
            check(member.name not in seen and member.isfile() and member.name.startswith("sources/")
                  and ".." not in member.name.split("/"), "Unsafe baseline")
            seen.add(member.name)
            if member.name in names:
                check(0 < member.size <= 64 * 1024 * 1024, "Metadata size")
                path = work / names.pop(member.name)
                path.parent.mkdir(exist_ok=True)
                path.write_bytes(src.extractfile(member).read())
                if path.parent.name == "feed":
                    (work / path.name).write_bytes(path.read_bytes())
    check(not names, "Incomplete signed snapshots")


if __name__ == "__main__":
    if sys.argv[1] == "--release":
        verify(Path(sys.argv[2]))
        sys.exit(0)
    directory = Path(sys.argv[1])
    verify(directory / "build")
    stage(directory)
