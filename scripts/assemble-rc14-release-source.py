#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Assemble RC14 source evidence. This does not grant release clearance."""
import argparse
import gzip
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tarfile
import tempfile
import urllib.request

ROOT = Path(__file__).resolve().parents[1]
BUILD = "9516fe0fe6742cf1c84a41c23bcca853cd695d3c"
ORIGINAL_SHA = "5f484795d1c68bd33b3eb7392ad6c85d9b785f480eb109f74e25e1e183579242"
SIGNER = "92C561DE55AE6552F3C736B82B0151090606D1D9"
KEY_SHA = "f5a73197ea11a233f0783aba5080ff47ec803c28b90f773d783b7b18a24a6b46"
BASE = "https://archive.openwrt.org/releases/25.12.6/"
METADATA = {
    "target/config.buildinfo": "a806cbb8394c4014cae202faabb9914bbc058b22b0ee1c0cc3bbbe307d2b5a5b",
    "target/feeds.buildinfo": "037f68494e8cf059f7cb49dbce7e0f73a3da4db1e73b2b8b7477ff2d2676f40b",
    "target/version.buildinfo": "47cc6a2e45cd952f6b4d5edaf3ba2259a038a8f7f834b37edcdac78f97078c9c",
    "target/sha256sums": "94bde51a10f1b8f463bff98472d0cafcf76fc805a65005e81c148e15db6e2562",
    "target/sha256sums.asc": "1ad2f1e19a6b1448378302bbbd298aeb555739ab2e06ad9ab2d91ba8bb159f7f",
    "packages/feeds.conf": "2860ccd1c487c0642ade8816e63b7e0d247f9befc4c1d25120aca015128595d1",
    "packages/sha256sums": "071f607e7c6eb095414908020c01938cf6738ac61c252f21a43588755db46b27",
    "packages/sha256sums.asc": "6b754b436616d88b63d1f6aeafab84776b9a514afa0be0f3b64111d8fc9cbf39",
}
URL_PATH = {"target": "targets/ramips/mt7621/", "packages": "packages/mipsel_24kc/"}
REPOS = {name: "https://github.com/openwrt/" + name + ".git"
         for name in ("openwrt", "packages", "luci")}
FRAMEWORK = {
    "openwrt": ("981c978eff636fc7d81f0ed17b00e2a6317c949a",
                ["Makefile", "Config.in", "COPYING", "LICENSES", "tools", "toolchain"]),
    "packages": ("eea195a6e57b8a2558d287c54f43dc0e1bbd8092", ["utils/collectd"]),
    "luci": ("a82301f7a96de8fa1e0ec120e63d83d0657477dc", ["luci.mk", "build"]),
}


def digest(path):
    with Path(path).open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def run(*args, **kwargs):
    return subprocess.run(args, check=True, **kwargs)


def git(repo, *args, **kwargs):
    return run("git", "-c", "gc.auto=0", "-c", "maintenance.auto=false",
               "-c", "core.autocrlf=false", "-c", "core.eol=lf",
               "-C", str(repo), *args, **kwargs)


def copy_file(src, dst):
    dst.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(src, dst)


def verify_manifest(root):
    manifest = root / "SOURCE-SHA256SUMS"
    seen = set()
    for line in manifest.read_text(encoding="utf-8").splitlines():
        match = re.fullmatch(r"([a-f0-9]{64})  \./(.+)", line)
        require(match is not None, "Invalid source checksum line")
        sha, name = match.groups()
        path = (root / name).resolve()
        require(path.is_relative_to(root.resolve()) and path.is_file() and name not in seen,
                "Invalid or duplicate source path " + name)
        require(digest(path) == sha, "Source checksum mismatch " + name)
        seen.add(name)
    actual = {p.relative_to(root).as_posix() for p in root.rglob("*") if p.is_file()}
    require(actual == seen | {"SOURCE-SHA256SUMS"}, "Unexpected source files")
    return len(seen)


def metadata(dest, local, gpg, tmp):
    key = ROOT / "packages/keys/openwrt-25.12-release.asc"
    require(digest(key) == KEY_SHA, "OpenWrt release key mismatch")
    copy_file(key, dest / "openwrt-release-key.asc")
    for name, sha in METADATA.items():
        scope, filename = name.split("/")
        out = dest / name
        out.parent.mkdir(parents=True, exist_ok=True)
        if local:
            copy_file(local / name, out)
        else:
            with urllib.request.urlopen(BASE + URL_PATH[scope] + filename, timeout=120) as response:
                with out.open("wb") as f:
                    shutil.copyfileobj(response, f)
        require(digest(out) == sha, "Pinned metadata mismatch " + name)
    home = tmp / "gnupg"
    home.mkdir(mode=0o700)
    copy_file(key, home / "release.asc")
    common = [gpg, "--homedir", ".", "--batch", "--no-autostart"]
    run(*common, "--yes", "--dearmor", "--output", "release.gpg", "release.asc",
        cwd=home, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    for scope in URL_PATH:
        sig = os.path.relpath(dest / scope / "sha256sums.asc", home).replace(os.sep, "/")
        sums = os.path.relpath(dest / scope / "sha256sums", home).replace(os.sep, "/")
        result = run(*common, "--no-default-keyring", "--keyring", "release.gpg",
                     "--status-fd", "1", "--verify", sig, sums, cwd=home,
                     stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        require("[GNUPG:] VALIDSIG " + SIGNER + " " in result.stdout and
                "8A8BC12F46B836C0F9CDB36F1D53D1877742E911" in result.stdout,
                "Unexpected OpenWrt signer")
    copy_file(ROOT / "docs/RC14_SIGNED_SOURCE_COMPARISON.json", dest / "signed-source-comparison.json")
    copy_file(ROOT / "docs/RC14_BINARY_PROVENANCE.json", dest / "binary-provenance.json")
    comparison = json.loads((dest / "signed-source-comparison.json").read_text())
    provenance = json.loads((dest / "binary-provenance.json").read_text())
    require(provenance["gitCommit"] == BUILD, "Provenance build mismatch")
    installed = {p["name"]: p for p in provenance["packages"]
                 if p["source"]["kind"] == "openwrt-signed-index"}
    require(len(installed) == 184 and len(comparison["packages"]) == 184, "Unexpected package count")
    require({p["name"] for p in comparison["packages"]} == set(installed), "Package set mismatch")
    sums = {}
    for scope in URL_PATH:
        entries = {}
        for line in (dest / scope / "sha256sums").read_text().splitlines():
            match = re.fullmatch(r"([a-f0-9]{64}) \*(.+)", line)
            require(match is not None, "Invalid signed checksum")
            entries[match[2]] = match[1]
        sums[scope] = entries
    for scope, names in (("target", ("config.buildinfo", "feeds.buildinfo", "version.buildinfo")),
                         ("packages", ("feeds.conf",))):
        for name in names:
            require(sums[scope].get(name) == digest(dest / scope / name),
                    "Build metadata is absent from signed manifest " + name)
    for row in comparison["packages"]:
        p = installed[row["name"]]
        filename = p["name"] + "-" + p["version"] + ".apk"
        prefix = "packages/mipsel_24kc/" if row["scope"] == "packages" else "targets/ramips/mt7621/"
        index = p["source"]["index"]
        require(index.startswith(prefix), "Package index mismatch")
        require(sums[row["scope"]].get(index[len(prefix):] + filename) == row["apkSha256"],
                "Signed APK checksum mismatch " + filename)


def repositories(tmp, git_root, catalog):
    result = {}
    for name, url in REPOS.items():
        if git_root:
            repo = git_root / ("openwrt-review-" + ("source" if name == "openwrt" else name))
        else:
            repo = tmp / ("git-" + name)
            repo.mkdir()
            git(repo, "init", "-q")
            git(repo, "remote", "add", "origin", url)
            revisions = sorted({v["revision"] for row in catalog if row["repo"] == name
                                for v in row["variants"]} | {FRAMEWORK[name][0]})
            for i in range(0, len(revisions), 20):
                git(repo, "fetch", "-q", "--depth=1", "--filter=blob:none", "origin", *revisions[i:i + 20])
        result[name] = repo
    return result


def archive(repo, revision, paths, dest):
    roots = git(repo, "ls-tree", "--name-only", revision, stdout=subprocess.PIPE,
                text=True).stdout.splitlines()
    notices = [p for p in ("LICENSE", "LICENSES", "COPYING", "NOTICE", "COPYRIGHT") if p in roots]
    dest.parent.mkdir(parents=True, exist_ok=True)
    with dest.open("wb") as f:
        git(repo, "archive", "--format=tar", revision, "--", *paths, *notices, stdout=f)


def assemble(args):
    require(digest(args.original) == ORIGINAL_SHA, "Original RC14 source artifact digest mismatch")
    catalog = json.loads((ROOT / "config/rc14-source-variants.json").read_text())
    with tempfile.TemporaryDirectory(prefix="ceylon-rc14-") as temp:
        tmp = Path(temp)
        with tarfile.open(args.original, "r:gz") as tf:
            for m in tf:
                require((m.name == "sources" or m.name.startswith("sources/")) and
                        (m.isfile() or m.isdir()), "Unexpected original archive entry")
                tf.extract(m, tmp, filter="data")
        root = tmp / "sources"
        print("Verified original source entries", verify_manifest(root), flush=True)
        (root / "SOURCE-SHA256SUMS").rename(root / "ORIGINAL-SOURCE-SHA256SUMS")
        require(json.loads((root / "build-info.json").read_text())["git_commit"] == BUILD,
                "Original source build mismatch")
        extra = root / "signed-release-evidence"
        metadata(extra, args.metadata_dir, args.gpg, tmp)
        copy_file(ROOT / "docs/RC14_WIFI_SOURCE_MATCH.json", extra / "wifi-source-match.json")
        run("node", str(ROOT / "scripts/verify-rc14-signed-apks.cjs"), str(extra),
            str(extra / "signed-apk-metadata-verification.json"))
        copy_file(ROOT / "config/rc14-source-variants.json", extra / "variant-catalog.json")
        copy_file(ROOT / "licenses/cgi-io-notices.txt", extra / "cgi-io-notices.txt")
        repos = repositories(tmp, args.git_root, catalog)
        for row in catalog:
            require(row["repo"] in repos and re.fullmatch(r"[A-Za-z0-9_./+-]+", row["recipe"])
                    and ".." not in row["recipe"], "Invalid recipe")
            directory = row["recipe"].rsplit("/", 1)[0]
            for variant in row["variants"]:
                require(re.fullmatch(r"[a-f0-9]{40}", variant["revision"]) and
                        re.fullmatch(r"[a-f0-9]{40}", variant["tree"]) and
                        variant["archive"] == "variants/" + row["repo"] + "-" + variant["tree"] + ".tar",
                        "Invalid variant")
                tree = git(repos[row["repo"]], "rev-parse", variant["revision"] + ":" + directory,
                           stdout=subprocess.PIPE, text=True).stdout.strip()
                require(tree == variant["tree"], "Source tree mismatch")
                out = extra / variant["archive"]
                archive(repos[row["repo"]], variant["revision"], [directory], out)
                require(digest(out) == variant["sha256"], "Source variant mismatch " + str(out))
                if row["recipe"] == "package/network/config/wifi-scripts/Makefile":
                    wifi = json.loads((extra / "wifi-source-match.json").read_text())
                    require(wifi["sourceRevision"] == variant["revision"] and
                            wifi["sourceTree"] == variant["tree"] and
                            wifi["sourceArchiveSha256"] == variant["sha256"],
                            "Wi-Fi source tree mismatch")
                    with tarfile.open(out) as source:
                        for entry in wifi["files"]:
                            actual = hashlib.sha256(source.extractfile(entry["sourcePath"]).read()).hexdigest()
                            require(actual == entry["sha256"], "Wi-Fi source file mismatch")
        for name, (revision, paths) in FRAMEWORK.items():
            archive(repos[name], revision, paths, extra / "framework" / (name + ".tar"))
        (extra / "README.txt").write_text(
            "Signed OpenWrt release metadata authenticates package checksums. Recipe variants\n"
            "are source candidates and do not establish exact compiler inputs. See the\n"
            "repository RC14_RELEASE_REVIEW.md for unresolved review items.\n",
            encoding="utf-8", newline="\n")
        files = sorted((p for p in root.rglob("*") if p.is_file()),
                       key=lambda p: p.relative_to(root).as_posix())
        with (root / "SOURCE-SHA256SUMS").open("w", encoding="utf-8", newline="\n") as f:
            for p in files:
                f.write(digest(p) + "  ./" + p.relative_to(root).as_posix() + "\n")
        files.append(root / "SOURCE-SHA256SUMS")
        args.output.parent.mkdir(parents=True, exist_ok=True)
        with args.output.open("xb") as raw, gzip.GzipFile(filename="", fileobj=raw, mode="wb",
                                                       mtime=0, compresslevel=6) as gz:
            with tarfile.open(fileobj=gz, mode="w|", format=tarfile.PAX_FORMAT) as tf:
                for p in sorted(files, key=lambda p: p.relative_to(root).as_posix()):
                    info = tarfile.TarInfo("sources/" + p.relative_to(root).as_posix())
                    info.size = p.stat().st_size
                    info.mode = 0o644
                    with p.open("rb") as f:
                        tf.addfile(info, f)
    print("Source bundle SHA-256", digest(args.output), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--original", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--metadata-dir", type=Path)
    parser.add_argument("--git-root", type=Path)
    parser.add_argument("--gpg", default="gpg")
    assemble(parser.parse_args())
