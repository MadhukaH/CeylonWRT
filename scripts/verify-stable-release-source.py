#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Verify the assembled STABLE bundle without extracting archive paths."""
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import sys
import tarfile

BANNED_LEGACY_ASSETS = (
    "rrdtool-1.0.50.tar.gz",
    "googlesans-regular.woff2",
    "typographica.woff2",
    "argon.woff",
    "argon.ttf",
    "argon.eot",
)


def verify(filename, root=None):
    base = Path(root) if root else Path(__file__).resolve().parents[1]
    review = json.loads((base / "config/stable-inputs.json").read_text())
    if not re.fullmatch("[a-f0-9]{64}", review.get("manifest_sha256") or ""):
        raise ValueError("Stable source manifest pending independent review")
    is_v2 = review.get("evidence_schema") == "v2-two-snapshot"
    hashes = {}
    small = {}
    with tarfile.open(filename, "r|gz") as archive:
        for entry in archive:
            path = PurePosixPath(entry.name)
            if (not entry.isfile() or path.is_absolute() or ".." in path.parts or
                    str(path) != entry.name or not entry.name.startswith("sources/")):
                raise ValueError("Unsafe archive entry " + entry.name)
            name = entry.name[len("sources/"):]
            if name in hashes:
                raise ValueError("Duplicate archive entry " + name)
            if is_v2:
                low = name.lower()
                if low.endswith(".bin") or any(low.endswith(b) for b in BANNED_LEGACY_ASSETS):
                    raise ValueError("Banned legacy or binary asset in source bundle: " + name)
            stream = archive.extractfile(entry)
            if name in ("SOURCE-SHA256SUMS", "build-info.json"):
                if entry.size > 10 * 1024 * 1024:
                    raise ValueError("Oversized metadata")
                content = stream.read()
                small[name] = content
                hashes[name] = hashlib.sha256(content).hexdigest()
            else:
                hashes[name] = hashlib.file_digest(stream, "sha256").hexdigest()
    if hashes.get("SOURCE-SHA256SUMS") != review["manifest_sha256"]:
        raise ValueError("STABLE evidence differs from the reviewed content")
    manifest = {}
    for line in small["SOURCE-SHA256SUMS"].decode("utf-8").splitlines():
        match = re.fullmatch(r"([a-f0-9]{64})  \./(.+)", line)
        if not match or match[2] in manifest:
            raise ValueError("Invalid checksum line")
        manifest[match[2]] = match[1]
    del hashes["SOURCE-SHA256SUMS"]
    if hashes != manifest:
        raise ValueError("Source bundle checksum manifest mismatch")
    info = json.loads(small["build-info.json"])
    if (info["git_commit"] != review["commit"] or info["version"] != "1.0.0"
            or info["device_profile"] != "tozed_zlt-s12-pro"
            or info["openwrt_release"] != "25.12.7"):
        raise ValueError("Unexpected stable build")
    for path in ("build-info.json", "package-manifest.txt", "sdk-source.tar.gz", "corresponding-source.tar.gz"):
        if hashes[path] != review["pins"]["build/" + path]:
            raise ValueError("Unreviewed stable input " + path)
    if not re.fullmatch("[a-f0-9]{40}", review["commit"]):
        raise ValueError("Unexpected firmware commit")
    if is_v2:
        required = (
            "signed-release-evidence/cgi-io-notices.txt",
            "signed-release-evidence/libubox-md5-notices.txt",
            "signed-release-evidence/Lucide-ISC-MIT.txt",
            "signed-release-evidence/Xorg-misc-misc-PD.txt",
            "signed-release-evidence/MBPI-PublicDomain.txt",
            "signed-release-evidence/target/sha256sums",
            "signed-release-evidence/target/sha256sums.asc",
            "signed-release-evidence/target/feeds.buildinfo",
            "signed-release-evidence/target/config.buildinfo",
            "signed-release-evidence/target/version.buildinfo",
            "signed-release-evidence/feed/sha256sums",
            "signed-release-evidence/feed/sha256sums.asc",
            "signed-release-evidence/feed/feeds.conf",
            "signed-release-evidence/packages.json",
            "signed-release-evidence/signed-index.json",
            "signed-release-evidence/EVIDENCE.sha256",
            "upstream-git-trees/target.tar.gz",
            "upstream-git-trees/base.tar.gz",
            "upstream-git-trees/packages.tar.gz",
            "upstream-git-trees/luci.tar.gz",
            "MediaTek-Ralink-firmware.txt",
            "package-manifest.txt",
            "sdk-source.tar.gz",
            "corresponding-source.tar.gz",
        )
        for name in required:
            if name not in hashes:
                raise ValueError("Missing v2 evidence " + name)
    else:
        for name in ("signed-release-evidence/cgi-io-notices.txt", "signed-release-evidence/variant-catalog.json",
                     "signed-release-evidence/signed-source-comparison.json",
                     "feed-recipes/openwrt-feed.tar", "feed-recipes/packages-feed.tar",
                     "feed-recipes/luci.tar", "downloads/ca-certificates_20261130.tar.xz",
                     "STABLE_INVENTORY.md", "file-comparison.json", "package-manifest.txt",
                     "signed-release-evidence/target/sha256sums.asc",
                     "signed-release-evidence/packages/sha256sums.asc",
                     "signed-release-evidence/framework/openwrt.tar",
                     "sdk-source.tar.gz", "corresponding-source.tar.gz"):
            if name not in hashes:
                raise ValueError("Missing evidence " + name)
        for entry in ("signed-release-evidence/target/feeds.buildinfo", "signed-release-evidence/target/sha256sums",
                      "signed-release-evidence/packages/sha256sums", "signed-release-evidence/packages/feeds.conf",
                      "signed-release-evidence/archive/feeds.conf", "signed-release-evidence/archive/sha256sums",
                      "signed-release-evidence/archive/sha256sums.asc", "target-build-recipes.tar",
                      "MediaTek-Ralink-firmware.txt", "upstream-notice-index.json"):
            if entry not in hashes:
                raise ValueError("Missing " + entry)
    if (not hashes.get("source-review.json") or hashes["source-review.json"] != review["review_sha256"]
            or info["sysupgrade_sha256"] != review["firmware_sha256"]):
        raise ValueError("Review or firmware mismatch")
    return len(hashes)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: verify-stable-release-source.py BUNDLE")
    print("Verified STABLE source entries", verify(sys.argv[1]))
