"""Capture offline candidate evidence. Never update release pins or publish."""
import concurrent.futures
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess as sp
import sys
import tempfile

ROOT = Path("build/evidence")
BASE = "https://downloads.openwrt.org/releases/25.12.7/"
SITES = {"target": "targets/ramips/mt7621/", "feed": "packages/mipsel_24kc/"}
SIGNER = "92C561DE55AE6552F3C736B82B0151090606D1D9"
PRIMARY = "8A8BC12F46B836C0F9CDB36F1D53D1877742E911"


def check(condition, message):
    if not condition:
        raise ValueError(message)


def digest(path):
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def fetch(url, path, expected=None):
    path.parent.mkdir(parents=True, exist_ok=True)
    sp.run(["curl", "--proto", "=https", "--proto-redir", "=https", "-fsSL",
            "--retry", "3", "--max-time", "150", "-o", str(path), url], check=True)
    if expected:
        check(digest(path) == expected, f"Digest mismatch: {path}")


def snapshot():
    ROOT.mkdir(parents=True)
    sums = {}
    with tempfile.TemporaryDirectory() as home:
        gpg = ["gpg", "--homedir", home, "--batch"]
        sp.run(gpg + ["--import", "packages/keys/openwrt-25.12-release.asc"], check=True)
        for kind, site in SITES.items():
            folder = ROOT / kind
            for name in ("sha256sums", "sha256sums.asc"):
                fetch(BASE + site + name, folder / name)
            status = sp.check_output(gpg + ["--status-fd", "1", "--verify",
                                     str(folder / "sha256sums.asc"), str(folder / "sha256sums")], text=True)
            check(any(line.startswith("[GNUPG:] VALIDSIG " + SIGNER + " ") and
                      line.endswith(" " + PRIMARY) for line in status.splitlines()), "Unexpected signer")
            for line in (folder / "sha256sums").read_text().splitlines():
                if not line.strip():
                    continue
                sha, key = line.split(maxsplit=1)
                key = site + key.removeprefix("*").removeprefix("./")
                check(re.fullmatch("[0-9a-f]{64}", sha) and key not in sums, key)
                sums[key] = sha
            files = ("feeds.conf",) if kind == "feed" else ("config.buildinfo", "feeds.buildinfo", "version.buildinfo")
            for name in files:
                fetch(BASE + site + name, folder / name, sums[site + name])
    (ROOT / "signed-index.json").write_text(json.dumps(sums, sort_keys=True))


def installed(raw):
    db = {}
    for entry in raw.split("\n\n"):
        row = dict(line.split(":", 1) for line in entry.splitlines() if line[:2] in ("P:", "V:", "C:"))
        if "P" not in row:
            continue
        name = row["P"]
        check(name not in db and re.fullmatch(r"[a-zA-Z0-9_.+~-]+", name), name)
        check(re.fullmatch(r"[a-zA-Z0-9_.+~-]+", row["V"]), name)
        check(re.fullmatch(r"Q1[A-Za-z0-9+/]{27}=", row["C"]), name)
        db[name] = row
    return db


def capture():
    dist = Path("dist")
    info = json.loads((dist / "build-info.json").read_bytes())
    image, = dist.glob("*.bin")
    check(info["git_commit"] == os.environ["GITHUB_SHA"] and digest(image) == info["sysupgrade_sha256"], "Build identity")
    offset = image.read_bytes().index(b"hsqs")
    raw = sp.check_output(["unsquashfs", "-offset", str(offset), "-cat", str(image), "lib/apk/db/installed"], text=True)
    db = installed(raw)
    manifest = (dist / "package-manifest.txt").read_text().splitlines()
    check(len(manifest) == len(db) == 199 and sorted(manifest) ==
          sorted(n + " - " + r["V"] for n, r in db.items()), "Unexpected manifest")
    sums = json.loads((ROOT / "signed-index.json").read_bytes())
    index = {}
    for key in sums:
        if key.endswith(".apk"):
            index.setdefault(Path(key).name, []).append(key)
    sdk = Path("build/sdk-packages")
    out = ROOT / "apks"
    out.mkdir()
    cache = {}
    for path in Path("build/imagebuilder").rglob("*.apk"):
        if path.is_file() and not path.is_symlink():
            cache.setdefault(digest(path), path)

    def save(row):
        name = row["P"] + "-" + row["V"] + ".apk"
        target = out / name
        if (sdk / name).is_file():
            shutil.copyfile(sdk / name, target)
            origin = "sdk"
        else:
            options = index.get(name, [])
            check(len(options) == 1, f"Ambiguous or absent signed APK: {name} {options}")
            origin, = options
            sha = sums[origin]
            if sha in cache:
                shutil.copyfile(cache[sha], target)
            else:
                fetch(BASE + origin, target, sha)
            check(digest(target) == sha, name)
        return dict(row, file=name, origin=origin, sha256=digest(target))

    with concurrent.futures.ThreadPoolExecutor(6) as pool:
        packages = list(pool.map(save, db.values()))
    check(sum(p["origin"] == "sdk" for p in packages) == 20, "SDK count")
    (ROOT / "packages.json").write_text(json.dumps(packages, indent=2))
    sp.run(["node", "scripts/check-build-apks.cjs", str(ROOT)], check=True)
    for name in ("build-info.json", "package-manifest.txt", "corresponding-source.tar.gz", "sdk-source.tar.gz", "SHA256SUMS"):
        shutil.copyfile(dist / name, ROOT / name)
    shutil.copyfile("packages/keys/openwrt-25.12-release.asc", ROOT / "release.asc")
    refs = dict(re.findall(r"^src-git (\w+) [^\s]+\^([a-f0-9]{40})$", (ROOT / "feed/feeds.conf").read_text(), re.M))
    check(refs["luci"].startswith(db["luci-base"]["V"].split("~")[1]), "LuCI feed mismatch")
    revision = (ROOT / "target/version.buildinfo").read_text().strip().split("-")[-1]
    check(re.fullmatch("[a-f0-9]{10,40}", revision), "Target revision")
    for label, repo, commit in [("target", "openwrt", revision), ("base", "openwrt", refs["base"]),
                                ("luci", "luci", refs["luci"]), ("packages", "packages", refs["packages"])]:
        fetch(f"https://codeload.github.com/openwrt/{repo}/tar.gz/{commit}", ROOT / "sources" / (label + ".tar.gz"))
    (ROOT / "review.json").write_text(json.dumps(dict(status="REVIEW_REQUIRED", run=os.environ["GITHUB_RUN_ID"],
        commit=info["git_commit"], image=info["sysupgrade_sha256"], feeds=refs, target=revision), indent=2))
    (ROOT / "EVIDENCE.sha256").write_text("".join(
        f"{digest(p)}  {p.relative_to(ROOT)}\n" for p in sorted(ROOT.rglob("*")) if p.is_file()))


if __name__ == "__main__":
    {"snapshot": snapshot, "capture": capture}[sys.argv[1]]()
