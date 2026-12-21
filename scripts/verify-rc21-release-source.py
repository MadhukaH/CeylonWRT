#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Verify the assembled RC21 bundle without extracting archive paths."""
import hashlib
import json
from pathlib import PurePosixPath
import re
import sys
import tarfile


def verify(filename):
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
            stream = archive.extractfile(entry)
            if name in ("SOURCE-SHA256SUMS", "build-info.json"):
                if entry.size > 10 * 1024 * 1024:
                    raise ValueError("Oversized metadata")
                content = stream.read()
                small[name] = content
                hashes[name] = hashlib.sha256(content).hexdigest()
            else:
                hashes[name] = hashlib.file_digest(stream, "sha256").hexdigest()
    if hashes.get("SOURCE-SHA256SUMS") != "a2a687f5a4906f116f3fd15a3ff92989a8869b75d48f465504ff8bc33e0b54fb":
        raise ValueError("RC21 evidence differs from the reviewed content")
    manifest = {}
    for line in small["SOURCE-SHA256SUMS"].decode("utf-8").splitlines():
        match = re.fullmatch(r"([a-f0-9]{64})  \./(.+)", line)
        if not match or match[2] in manifest:
            raise ValueError("Invalid checksum line")
        manifest[match[2]] = match[1]
    del hashes["SOURCE-SHA256SUMS"]
    if hashes != manifest:
        raise ValueError("Source bundle checksum manifest mismatch")
    if json.loads(small["build-info.json"])["git_commit"] != "cb809ee82b070ab9209803f91dc8a95498095003":
        raise ValueError("Unexpected firmware commit")
    for name in ("signed-release-evidence/variant-catalog.json",
                 "signed-release-evidence/signed-source-comparison.json",
                 "feed-recipes/openwrt-feed.tar", "feed-recipes/packages-feed.tar",
                 "feed-recipes/luci.tar", "downloads/ca-certificates_20261130.tar.xz",
                 "RC21_INVENTORY.md", "file-comparison.json", "package-manifest.txt",
                 "signed-release-evidence/target/sha256sums.asc",
                 "signed-release-evidence/packages/sha256sums.asc",
                 "signed-release-evidence/framework/openwrt.tar",
                 "sdk-source.tar.gz", "corresponding-source.tar.gz"):
        if name not in hashes:
            raise ValueError("Missing evidence " + name)
    return len(hashes)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: verify-rc21-release-source.py BUNDLE")
    print("Verified RC21 source entries", verify(sys.argv[1]))
