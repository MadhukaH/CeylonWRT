#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Assemble RC16, RC17, RC18, RC20 or RC21 evidence from pinned inputs without granting publication."""
import argparse
import gzip
import hashlib
import io
import json
from pathlib import Path
import subprocess
import runpy
import tarfile

ROOT = Path(__file__).resolve().parents[1]
REV = {
    "openwrt": "b5d9aadbded572a880250b823718d247c4238c0a",
    "packages": "68f46d5b72031fee03fb43cce1ec09899c4e7dc2",
    "luci": "4574ce50db23612dffab7edd4ea2c3ac4bdc72c6",
}
PINS = {
    "baseline.tar.gz": "d3f36305c41bf40b92a9c19abe4fd42cc4edfdc2832ae661b18eef9153f516e9",
    "ca-certificates_20261130.tar.xz": "d469c8dd18e7a86ea8eb2a6ec15b7febdcc7aaf97793dcb63b4ceecb3e9a6e20",
    "feeds.conf": "c3028ca73b3ae232a71dd870a19947b8d3a616f21fe0f87b8561e31dbf531aaf",
    "sha256sums": "ddd223122e3fda669b54247b289ad5431451d3a044df94c07683778a7f7c6ca6",
    "sha256sums.asc": "1877a604f0a12af3b48fb88000c1f860fc61757d1e20b99968ecdd4498014869",
    "build/build-info.json": "c6b8dedd9207b187ef73c2d6f507fd204b6d22d3a398d5963364d3ed74c9d9f3",
    "build/package-manifest.txt": "29a08571d6bb06b27b409459aa9bd3eb8ef39d23bc006cace7b5255e68bbdcef",
    "build/sdk-source.tar.gz": "67ea97143047dcacc1c4caf8630b03de49077a4f6fb411055bd078f881c10811",
    "build/corresponding-source.tar.gz": "68b765fa1578251b95f9cb73c10fa6659533acc3549230348a59f8ec5ca65139",
}


def require(condition, reason):
    if not condition:
        raise ValueError(reason)


def recipes(work, repo, revision, offline, full=False):
    name = "luci.tar" if repo == "luci" else repo + "-feed.tar"
    source = work / name
    if not offline:
        checkout = work / repo
        git = ["git", "-C", str(checkout), "-c", "core.autocrlf=false", "-c", "core.eol=lf"]
        subprocess.run(["git", "init", "-q", str(checkout)], check=True)
        subprocess.run(git + ["remote", "add", "origin", f"https://github.com/openwrt/{repo}.git"], check=True)
        subprocess.run(git + ["fetch", "--depth=1", "--filter=blob:none", "origin", revision], check=True)
        catalog = [] if full else json.loads((ROOT / "config/rc14-source-map.json").read_text())
        paths = {str(Path(p["file"]).parent.as_posix()) for p in catalog if p.get("repo") == repo}
        paths.update({"openwrt": ["LICENSES", "include", "scripts"], "packages": ["utils/collectd"],
                      "luci": ["LICENSE", "NOTICE", "luci.mk", "build"]}[repo])
        subprocess.run(git + ["archive", "--output=" + str(source.resolve()), revision, "--", *([] if full else sorted(paths))], check=True)
    # Normalize git archive timestamps, ownership and optional pax headers.
    buf = io.BytesIO()
    with tarfile.open(source) as src, tarfile.open(fileobj=buf, mode="w") as dst:
        require(src.pax_headers.get("comment") == revision, name)
        for member in sorted(src.getmembers(), key=lambda entry: entry.name):
            require(not member.name.startswith("/") and ".." not in member.name.split("/"), member.name)
            if member.isdir():
                continue
            require(member.isfile() or member.issym(), member.name)
            entry = tarfile.TarInfo(member.name)
            entry.mode = 0o755 if member.mode & 0o111 else 0o644
            entry.size, entry.type, entry.linkname = member.size, member.type, member.linkname
            dst.addfile(entry, src.extractfile(member) if member.isfile() else None)
    return name, buf.getvalue()


def assemble(work, output, offline, candidate="RC16"):
    pins = PINS.copy()
    run = "50521920235"
    if candidate == "RC17":
        run = "50528783095"
        pins.update({
            "build/build-info.json": "e1dc36ddb26bc4bf0970cdec3d73664a8e8d9510addfbb98419fcd9058b93165",
            "build/sdk-source.tar.gz": "486271ef52d5e4e1a0362886f55b0f3161216925ff6f1bdb1fc62796da8eb510",
            "build/corresponding-source.tar.gz": "ec75d8a47866217e23da7de9e440ff7bb45b6d483830bebe9654408ae980a082",
        })
    if candidate == "RC18":
        run = "50583580506"
        pins.update({
            "build/build-info.json": "b039c066d6536f42eb6a4e90ba367d925c8c450a492105358e3ccde909154a7c",
            "build/sdk-source.tar.gz": "208fe78f4ad7ac603b65bcaac68f14ba6b5214f1bbe5401e6562af9267cf7c47",
            "build/corresponding-source.tar.gz": "2e0ffd690877444a3116e66d84850f1511eb04d0d4f9bed9cbb30b5f5208aa7e",
        })
    if candidate == "RC20":
        run = "50592599431"
        pins.update({
            "build/build-info.json": "76fee280286b93a92ef5cf44becbb941527dc502d8f4ade6912078f8e104d697",
            "build/sdk-source.tar.gz": "b8217e6cc16eeb309cb205c7c964408cb9673bc23b83e240174f9e4bd1b9fd33",
            "build/corresponding-source.tar.gz": "2ec05a515022f02c96f90bd8c1643b0161f3f0645e5e7dfec0c9908502be657d",
        })
    revisions = REV.copy()
    if candidate == "STABLE":
        runpy.run_path(str(ROOT / "scripts/stable-review.py"))["verify"](work / "build")
        review = json.loads((ROOT / "config/stable-inputs.json").read_text())
        if review.get("evidence_schema") == "v2-two-snapshot":
            return assemble_stable_v2(work, output, review)
        run = review["build_run_id"]
        require(str(run).isdigit() and int(run) > 0, "Stable build run")
        require(set(review["pins"]) == set(PINS), "Incomplete stable input pins")
        require(review["pins"]["baseline.tar.gz"] != PINS["baseline.tar.gz"],
                "Reject legacy RC14 baseline")
        require(set(review["revisions"]) == set(REV), "Incomplete feed revisions")
        pins = review["pins"]
        revisions = review["revisions"]
        require(all(len(r) == 40 and all(c in "0123456789abcdef" for c in r)
                    for r in revisions.values()), "Invalid feed revision")
    if candidate == "RC21":
        run = "50732352301"
        revisions["luci"] = "5e806288dfad043d30e08ae1203f2858035e0e40"
        pins.update({
            "feeds.conf": "d45b5b2db4754a55588382076f958afb262d28426678978eb67290453f09d2d4",
            "sha256sums": "30407a2de09912507852ac2e47ea4c7a51abef6c56dbb9896784402971d79c03",
            "sha256sums.asc": "4e1e2ae18e5a2fda182e3d78b1b0e6b1bb554eb3cdb28660d9c47ef9c57264b4",
            "build/build-info.json": "8e387fa215d62beaca70fa2f16ede16460a37de2ea56c62a99497c26791a7f1d",
            "build/sdk-source.tar.gz": "5dce140a98f9849397fb453789886cff31c3a3288e7e3aeef4f0753b807af6d9",
            "build/package-manifest.txt": "b7a913975f43e6fc533a95fb22c0adc629d72b1156aae3b35c84ef59d26afcc8",
            "build/corresponding-source.tar.gz": "90b5ee5ed9cd3e1a1bd3269a30202b38806a78df6de285449191164dfa61ed9e"
        })
    for name, expected in pins.items():
        with (work / name).open("rb") as handle:
            require(hashlib.file_digest(handle, "sha256").hexdigest() == expected, name)
    build = work / "build"
    report = json.loads((ROOT / f"docs/{candidate}_BINARY_PROVENANCE.json").read_text())
    info = json.loads((build / "build-info.json").read_text())
    require(info["git_commit"] == report["gitCommit"] and info["sysupgrade_sha256"] == report["firmwareSha256"], "Build")
    if candidate == "STABLE":
        require(info["version"] == "1.0.0" and info["git_commit"] == review["commit"]
                and info["openwrt_release"] == "25.12.7"
                and info["device_profile"] == "tozed_zlt-s12-pro", "Wrong stable target")
    manifest = dict(line.split(" - ") for line in (build / "package-manifest.txt").read_text().splitlines())
    expected_count = review["package_count"] if candidate == "STABLE" else 199
    require(len(manifest) == len(report["packages"]) == expected_count > 0, "Count")
    if candidate == "STABLE":
        comparison = json.loads((ROOT / "docs/STABLE_FILE_COMPARISON.json").read_text())
        require(len(comparison) == len(manifest) and {p["name"] for p in comparison} == set(manifest),
                "Stable package comparison mismatch")
        require(all(p["missing"] == p["skipped"] == 0 for p in comparison), "Incomplete file comparison")
    hashes = {}
    with output.open("wb") as raw, gzip.GzipFile(filename="", fileobj=raw, mode="wb", mtime=0, compresslevel=2) as gz, tarfile.open(fileobj=gz, mode="w|") as out:
        def add(name, data):
            require(name not in hashes and ".." not in name.split("/") and not name.startswith("/"), name)
            item = tarfile.TarInfo("sources/" + name)
            item.size = len(data)
            out.addfile(item, io.BytesIO(data))
            hashes[name] = hashlib.sha256(data).hexdigest()

        with tarfile.open(work / "baseline.tar.gz", "r|gz") as baseline:
            for item in baseline:
                if not item.isfile():
                    continue
                name = item.name.removeprefix("sources/")
                if name.startswith(("downloads/", "recipes/", "notices/", "signed-release-evidence/framework/",
                                    "signed-release-evidence/variants/", "signed-release-evidence/target/")) or name in (
                        "MediaTek-Ralink-firmware.txt", "target-build-recipes.tar", "upstream-notice-index.json",
                        "signed-release-evidence/variant-catalog.json", "signed-release-evidence/cgi-io-notices.txt",
                        "signed-release-evidence/openwrt-release-key.asc"):
                    if candidate == "STABLE" and name == "downloads/ca-certificates_20261130.tar.xz":
                        continue
                    data = baseline.extractfile(item).read()
                    if name == "signed-release-evidence/target/sha256sums":
                        target = set(data.decode().splitlines())
                    add(name, data)
        if candidate == "STABLE":
            for part in ("target", "feed", "archive"):
                meta = "feeds.buildinfo" if part == "target" else "feeds.conf"
                for file in ("sha256sums", "sha256sums.asc", meta):
                    entry = f"signed-release-evidence/{part}/{file}"
                    content = (work / part / file).read_bytes()
                    if part == "target":
                        require(hashes[entry] == hashlib.sha256(content).hexdigest(), entry)
                    elif part == "archive":
                        add(entry, content)
            add("source-review.json", (ROOT / "docs/STABLE_SOURCE_REVIEW.json").read_bytes())
            partial = (ROOT / "docs/STABLE_PARTIAL_NOTICES.txt").read_bytes()
            require(hashlib.sha256(partial).hexdigest() == "4fbf700d6034cc8c7b6501ea3e25c304071c37afca5b1828122dd6d544083034", "Changed package notices")
            add("phase62-notices.txt", partial)
            for filename, digest in (
                ("STABLE_PHASE67.json", "15ea9e6cff748c7dca591389068da796a23a67e5dda81a0b063b38fbe186dc79"),
                ("STABLE_PHASE67_NOTICES.txt", "c72704fd74e64d41319bf955174a0a05973cdca1ef4f93ba3f4b655043528a9f"),
                ("STABLE_PHASE66.json", "086dd9e4d3efe1ac1aa9639fc50b7fc718f79aa11359e7a684aca20f777f0ced"),
                ("STABLE_PHASE66_NOTICES.txt", "3a6409f5a20f51b970a7a2f235ea697353bcced077f7b684bfcf2d1d89f98fae"),
                ("STABLE_PHASE65.json", "cae247918af1d9675f3d35ac2d718e38f368814b11abcda51c268fa161f452db"),
                ("STABLE_PHASE65_NOTICES.txt", "e54764c3e3ac8348a45dd48e9e219cf5628e21d0cc7884a3bdd034128d754440"),
                ("STABLE_PHASE64.json", "70be73d7c1a27ae6d9b0cd8d4d0df9479be726b1da1c94630138c060afe5e887"),
                ("STABLE_PHASE64_NOTICES.txt", "75dbb0178996573f3e9fe42e3834c4ceb3de2cd5d678a854cc79c70f6fe0e778"),
                ("STABLE_PHASE63.json", "9e70b4639447e0d2792648670581a697145ca85a69243c32863b4f09c161df51"),
                ("STABLE_PHASE63_NOTICES.txt", "b1aec4d9fbb55e354d6875d26ee6e99cc958dbc6f48fc1650b8051d30fcb6beb"),
            ):
                payload = (ROOT / "docs" / filename).read_bytes()
                require(hashlib.sha256(payload).hexdigest() == digest, filename)
                add(filename, payload)
        package_sums = set((work / "sha256sums").read_text().splitlines())
        if candidate == "STABLE":
            package_sums.update((work / "archive/sha256sums").read_text().splitlines())
        for row in report["packages"]:
            name, version = row["name"], row["version"]
            require(manifest.pop(name) == version, name)
            if row["official"]:
                index = row["official"][0]["index"]
                is_target = index.startswith("targets/ramips/mt7621/")
                path = "/".join(index.split("/")[3 if is_target else 2:]) + name + "-" + version + ".apk"
                require(row["apkSha256"] + " *" + path in (target if is_target else package_sums), path)
                identity = row["official"][0]["identity"]
            else:
                sdk = row["sdk"][0]
                require(Path(sdk["file"]).name == sdk["file"], name)
                require(hashlib.sha256((work / "sdk" / sdk["file"]).read_bytes()).hexdigest() == row["apkSha256"], name)
                identity = sdk["identity"]
            require(len(row["installedIdentity"]) == 40 and identity.startswith(row["installedIdentity"]), name)
        for repo, revision in revisions.items():
            if candidate == "STABLE":
                feed = "base" if repo == "openwrt" else repo
                lines = (work / "feeds.conf").read_text().splitlines()
                require(any(line.split()[:2] == ["src-git", feed] and line.endswith("^" + revision)
                            for line in lines), repo)
            else:
                require(revision in (work / "feeds.conf").read_text(), repo)
            name, data = recipes(work, repo, revision, offline, candidate == "STABLE")
            add("feed-recipes/" + name, data)
        add("downloads/ca-certificates_20261130.tar.xz", (work / "ca-certificates_20261130.tar.xz").read_bytes())
        for name in ("feeds.conf", "sha256sums", "sha256sums.asc"):
            add("signed-release-evidence/packages/" + name, (work / name).read_bytes())
        for name in ("build-info.json", "corresponding-source.tar.gz", "sdk-source.tar.gz", "package-manifest.txt"):
            add(name, (build / name).read_bytes())
        add(f"{candidate}_INVENTORY.md", (ROOT / f"docs/{candidate}_INVENTORY.md").read_bytes())
        add("signed-release-evidence/signed-source-comparison.json", (ROOT / f"docs/{candidate}_BINARY_PROVENANCE.json").read_bytes())
        add("file-comparison.json", (ROOT / f"docs/{candidate}_FILE_COMPARISON.json").read_bytes())
        if candidate == "STABLE":
            for row in json.loads((ROOT / "docs/STABLE_SOURCE_REVIEW.json").read_text()):
                for field in ("notices", "source"):
                    for entry, digest in row[field].items():
                        require(entry in hashes and hashes[entry] == digest, entry)
            add("README.txt", b"OpenWrt 25.12.7. See source-review.json, STABLE_INVENTORY.md and the signed target and package snapshots.\n")
        else:
            add("README.txt", f"{candidate} build {run}. Use feed-recipes with signed-release-evidence/packages/feeds.conf, target-build-recipes with target buildinfo and the {candidate} SDK and project archives. Use ca-certificates_20261130. Historical recipe variants, notices and framework snapshots from RC14 are supplementary.\n".encode())
        for path in sorted(hashes):
            if path.startswith("feed-recipes/") or "/" not in path:
                print("Source entry", path, hashes[path])
        add("SOURCE-SHA256SUMS", "".join(f"{hashes[n]}  ./{n}\n" for n in sorted(hashes)).encode())
    print("Evidence manifest", hashes["SOURCE-SHA256SUMS"])


def assemble_stable_v2(work, output, review):
    """Assemble v2-two-snapshot STABLE source bundle without legacy RC14 baseline coupling."""
    build = work / "build"
    evid = work / "evidence"
    sdk = work / "sdk"
    require(evid.is_dir() and sdk.is_dir(), "Missing evidence or sdk directory")
    expected_sdk = review.get("sdk_package_count", 20)
    sdk_apks = sorted(sdk.glob("*.apk"))
    require(len(sdk_apks) == expected_sdk, f"Expected {expected_sdk} SDK APKs")
    banned = ("rrdtool-1.0.50.tar.gz", "googlesans-regular.woff2", "typographica.woff2",
              "argon.woff", "argon.ttf", "argon.eot")
    hashes = {}
    with output.open("wb") as raw, gzip.GzipFile(filename="", fileobj=raw, mode="wb", mtime=0, compresslevel=2) as gz, tarfile.open(fileobj=gz, mode="w|") as out:
        def add(name, data):
            low = name.lower()
            require(not low.endswith(".bin") and not any(low.endswith(b) for b in banned), "Banned asset: " + name)
            require(name not in hashes and ".." not in name.split("/") and not name.startswith("/"), name)
            item = tarfile.TarInfo("sources/" + name)
            item.size = len(data)
            out.addfile(item, io.BytesIO(data))
            hashes[name] = hashlib.sha256(data).hexdigest()

        for fn in ("build-info.json", "corresponding-source.tar.gz", "sdk-source.tar.gz", "package-manifest.txt"):
            add(fn, (build / fn).read_bytes())
        add("source-review.json", (ROOT / "docs/STABLE_SOURCE_REVIEW.json").read_bytes())
        add("MediaTek-Ralink-firmware.txt", (ROOT / "licenses/MediaTek-Ralink-firmware.txt").read_bytes())
        for lic in ("cgi-io-notices.txt", "libubox-md5-notices.txt", "Lucide-ISC-MIT.txt",
                    "Xorg-misc-misc-PD.txt", "MBPI-PublicDomain.txt"):
            add("signed-release-evidence/" + lic, (ROOT / "licenses" / lic).read_bytes())
        for fn in ("EVIDENCE.sha256", "packages.json", "signed-index.json", "release.asc"):
            add("signed-release-evidence/" + fn, (evid / fn).read_bytes())
        for part in ("target", "feed"):
            for p in sorted((evid / part).rglob("*")):
                if p.is_file():
                    add(f"signed-release-evidence/{part}/{p.relative_to(evid / part).as_posix()}", p.read_bytes())
        for p in sorted((evid / "sources").glob("*.tar.gz")):
            add("upstream-git-trees/" + p.name, p.read_bytes())
        dl_dir = work / "downloads"
        if dl_dir.is_dir():
            for p in sorted(dl_dir.iterdir()):
                if p.is_file() and p.name.lower() != "rrdtool-1.0.50.tar.gz":
                    add("downloads/" + p.name, p.read_bytes())
        add("README.txt", b"CeylonWRT v1.0.0 OpenWrt 25.12.7 v2 two-snapshot corresponding source bundle.\n")
        add("SOURCE-SHA256SUMS", "".join(f"{hashes[n]}  ./{n}\n" for n in sorted(hashes)).encode())
    print("Evidence manifest", hashes["SOURCE-SHA256SUMS"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("work", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--offline", action="store_true", help="Use already archived feed revisions")
    parser.add_argument("--candidate", choices=("RC16", "RC17", "RC18", "RC20", "RC21", "STABLE"), default="RC16")
    args = parser.parse_args()
    assemble(args.work, args.output, args.offline, args.candidate)
