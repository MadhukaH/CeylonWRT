#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Index license notices inside verified source archives without extracting paths."""
import hashlib
import json
import pathlib
import re
import subprocess
import sys
import tarfile


def scan(archive):
    process = None
    if archive.name.endswith(".zst"):
        process = subprocess.Popen(["zstd", "-dc", "--", str(archive)], stdout=subprocess.PIPE)
        stream = tarfile.open(fileobj=process.stdout, mode="r|")
    else:
        stream = tarfile.open(archive, mode="r|*")
    notices = []
    count = 0
    try:
        with stream:
            for member in stream:
                parts = pathlib.PurePosixPath(member.name).parts
                if not member.isfile() or not parts:
                    continue
                base = parts[-1].upper()
                if not (re.match(r"^(LICENSE|LICENCE|COPYING|NOTICE|COPYRIGHT)([._-]|$)", base)
                        or "LICENSES" in (part.upper() for part in parts[:-1])):
                    continue
                count += 1
                if member.size > 262144 or len(parts) > 8:
                    continue
                content = stream.extractfile(member).read()
                spdx = sorted(set(re.findall(
                    rb"SPDX-License-Identifier:\s*([^\r\n*]+)", content[:16384])))
                notices.append({
                    "path": member.name,
                    "sha256": hashlib.sha256(content).hexdigest(),
                    "spdx": [item.decode("utf-8", "replace").strip() for item in spdx[:10]],
                })
                notices.sort(key=lambda item: (item["path"].count("/"), item["path"]))
                del notices[100:]
    finally:
        if process:
            while process.stdout.read(1024 * 1024):
                pass
            process.stdout.close()
            if process.wait() != 0:
                raise RuntimeError("zstd failed for " + archive.name)
    return {"notice_count": count, "notice_files": notices}


def main():
    directory, output = map(pathlib.Path, sys.argv[1:3])
    result = {}
    for archive in sorted(directory.iterdir()):
        if archive.is_file():
            result[archive.name] = scan(archive)
    output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print("Indexed source archives:", len(result))
    print("Archives without identified notices:", [name for name, row in result.items() if not row["notice_count"]])


if __name__ == "__main__":
    main()
