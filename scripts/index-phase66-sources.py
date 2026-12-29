"""Recreate the private Phase 66 regular-file digest index without unpacking to disk."""
import argparse
import hashlib
import io
import json
from pathlib import Path
import tarfile

import zstandard


def require(condition, message):
    if not condition:
        raise ValueError(message)


def scan(blob):
    stream = io.BytesIO(blob)
    if blob.startswith(bytes.fromhex("28b52ffd")):
        stream = zstandard.ZstdDecompressor().stream_reader(stream)
    result = {}
    with stream, tarfile.open(fileobj=stream, mode="r|*") as archive:
        for entry in archive:
            if entry.isfile():
                require(entry.name not in result, "Duplicate regular file " + entry.name)
                with archive.extractfile(entry) as member:
                    result[entry.name] = hashlib.file_digest(member, "sha256").hexdigest()
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("baseline", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    root = Path(__file__).resolve().parents[1]
    cfg = json.loads((root / "config/stable-inputs.json").read_bytes())
    report = json.loads((root / "docs/STABLE_PHASE66.json").read_bytes())
    require(cfg["firmware_sha256"] == report["firmware_sha256"], "Candidate mismatch")
    expected = {}
    for row in report["packages"].values():
        for name, digest in row["source"].items():
            if name.startswith("downloads/"):
                require(expected.setdefault(name, digest) == digest, "Conflicting digest")
    require(set(expected) == set(report["archives"]), "Unexpected archive list")
    results = {}
    with args.baseline.open("rb") as source:
        require(hashlib.file_digest(source, "sha256").hexdigest() ==
                cfg["pins"]["baseline.tar.gz"], "Baseline mismatch")
        source.seek(0)
        with tarfile.open(fileobj=source, mode="r|gz") as baseline:
            for item in baseline:
                name = item.name.removeprefix("sources/")
                if name not in expected:
                    continue
                require(item.isfile() and name not in results, name)
                blob = baseline.extractfile(item).read()
                require(hashlib.sha256(blob).hexdigest() == expected[name], name)
                results[name] = scan(blob)
                require(len(results[name]) == report["archives"][name], name)
    require(set(results) == set(expected), "Missing archives")
    payload = (json.dumps(results, indent=2, sort_keys=True) + "\n").encode()
    require(hashlib.sha256(payload).hexdigest() == report["private_index_sha256"], "Index mismatch")
    with args.output.open("xb") as dest:
        dest.write(payload)
    print("Verified", len(results), "archives and", sum(map(len, results.values())), "regular files")


if __name__ == "__main__":
    main()
