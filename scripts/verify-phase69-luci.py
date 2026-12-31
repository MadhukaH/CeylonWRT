"""Compare Phase 68 LuCI sources with the upstream Git tree and historical tree."""
import argparse
import hashlib
from pathlib import Path
import tarfile

REV = "231d1eb63b1550cec50a4fcf8ae7684447804d93"
TREE = "d783d5daa0aa7ae9c255d9868db963e74319dccf"
OLD = "92e0a3d3d1633bcbf3e0ddecb81ceee17afcec3205e5403eee5633957fc9ebdd"
NEW = "fa7950a34574ebf991f2fb34a9f17264464acc0daa2ef680d2cd6352fe1b76d9"


def oid(kind, data):
    header = f"{kind} {len(data)}\0".encode()
    return hashlib.sha1(header + data, usedforsecurity=False).digest()


def git_tree(items):
    children = {}
    for path, entry in items.items():
        head, _, tail = path.partition("/")
        if tail:
            children.setdefault(head, {})[tail] = entry
        else:
            children[head] = entry
    payload = bytearray()
    for name in sorted(children, key=lambda k: (k + ("/" if isinstance(children[k], dict) else "")).encode()):
        child = children[name]
        mode, digest = ("40000", git_tree(child)) if isinstance(child, dict) else child
        payload.extend(mode.encode() + b" " + name.encode() + b"\0" + digest)
    return oid("tree", payload)


def read(path, digest, prefix=""):
    files = {}
    with path.open("rb") as f:
        if hashlib.file_digest(f, "sha256").hexdigest() != digest:
            raise ValueError(path)
    with tarfile.open(path) as archive:
        for member in archive:
            if member.isdir():
                continue
            key = member.name.removeprefix(prefix)
            if not member.name.startswith(prefix) or key in files or ".." in key.split("/"):
                raise ValueError(member.name)
            if member.issym():
                data, mode = member.linkname.encode(), "120000"
            elif member.isfile():
                data = archive.extractfile(member).read()
                mode = "100755" if member.mode & 0o111 else "100644"
            else:
                raise ValueError(key)
            files[key] = mode, oid("blob", data)
    return files


def verify(old, new):
    before = read(old, OLD)
    after = read(new, NEW, f"luci-{REV}/")
    if git_tree(after).hex() != TREE:
        raise ValueError("Upstream tree mismatch")
    changed = sorted(k for k in before.keys() | after.keys() if before.get(k) != after.get(k))
    base = "applications/luci-app-attendedsysupgrade/htdocs/luci-static/resources/view/"
    if changed != [base + "attendedsysupgrade/overview.js", base + "status/include/11_upgrades.js"]:
        raise ValueError((len(changed), changed[:5]))
    return len(after), changed


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("old", type=Path)
    parser.add_argument("new", type=Path)
    args = parser.parse_args()
    print(verify(args.old, args.new))
