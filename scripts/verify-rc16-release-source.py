#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Verify the assembled RC16 bundle without extracting archive paths."""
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
    if hashes.get("SOURCE-SHA256SUMS") != "5108633b13db770530c078f7d3cf8fc97a4bda9a24bd1ff02cc11061da074414":
        raise ValueError("RC16 evidence differs from the reviewed content")
    manifest = {}
    for line in small["SOURCE-SHA256SUMS"].decode("utf-8").splitlines():
        match = re.fullmatch(r"([a-f0-9]{64})  \./(.+)", line)
        if not match or match[2] in manifest:
            raise ValueError("Invalid checksum line")
        manifest[match[2]] = match[1]
    del hashes["SOURCE-SHA256SUMS"]
    if hashes != manifest:
        raise ValueError("Source bundle checksum manifest mismatch")
    if json.loads(small["build-info.json"])["git_commit"] != "0364147ec36a0e8cc68d5ef849cc330755988bed":
        raise ValueError("Unexpected firmware commit")
    for name in ("signed-release-evidence/variant-catalog.json",
                 "signed-release-evidence/signed-source-comparison.json",
                 "feed-recipes/openwrt-feed.tar", "feed-recipes/packages-feed.tar",
                 "feed-recipes/luci.tar", "downloads/ca-certificates_20261130.tar.xz",
                 "RC16_INVENTORY.md", "file-comparison.json", "package-manifest.txt",
                 "signed-release-evidence/target/sha256sums.asc",
                 "signed-release-evidence/packages/sha256sums.asc",
                 "signed-release-evidence/framework/openwrt.tar",
                 "sdk-source.tar.gz", "corresponding-source.tar.gz"):
        if name not in hashes:
            raise ValueError("Missing evidence " + name)
    return len(hashes)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: verify-rc16-release-source.py BUNDLE")
    print("Verified RC16 source entries", verify(sys.argv[1]))
