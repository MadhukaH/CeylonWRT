#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Replace all 26 legacy argon.woff2-derived SVGs with verified Lucide Icons (ISC/MIT)."""
import hashlib
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
LUCIDE_VERSION = "1.98.0"
LUCIDE_TARBALL_SHA256 = "1a9a1321e3653a2638814ca49aaa6923479e37f2f39aa02c7515b06e63d9ad26"
LICENSE_SHA256 = "b495047bd93a9b06913511076f504daba17d5bbeb3e0650f3bb53a4220329c57"

OLD_ICONS = {
    "asterisk.svg": "94421d7e9b5f6d373c9aeb8fd336986a90cfb25963d197808c8d3365000d97fc",
    "bandwidth_monitor.svg": "105f33990940c068c692452be7c718db5f4b539184373355393c34baec395836",
    "check.svg": "2be7d48c30bb54a35a96a3cf97e0c61103e1a0b66e38fa32754c5fc2ed35f2ad",
    "close.svg": "3dd85562fee61bcd50fb6a25b4ffe8512f7231a5d162bfdcae813b6b80f0be9d",
    "control.svg": "f892bdfad49f1f25907eb9456653776dc0bd765105a828d92331048bc017a0d7",
    "default.svg": "f19903c6783bc4e62dfd3ace94c0cdd371ce73eddbedaa6041bf1e18fd29b737",
    "delete.svg": "d4f85487ff43a8715450267e756a4d3659a5034a4e38f71bd47ed18233ebd4ae",
    "docker.svg": "478c0440901293466dee39a72a2c45bc649c8f58f6153dde24ba71d525c5f923",
    "edit.svg": "412e986caaa58a7705044aa990a1c5ba29d95c32039b5285d34c22cf2cc98ca6",
    "heart.svg": "7de43ceb558f4291f58e0d7e02a02bb1deda4031303752dc25195eb4331df10e",
    "hello-world.svg": "85e9aaf21ca3eb2776a3eca22d6b09127236848e30bd08dc8fd1a7adf52d3538",
    "help.svg": "111598f8c130094e699a4870b3f5c9448c1ab1a23cf65ed00daa285048b16238",
    "loading.svg": "28d8da933d7e65106651a39e4f304b83002ae249890c0c920fd74f5045b3831e",
    "logout.svg": "2f52f88d4d31b15114346de7826a8ff406124c4583d939161260a9842bdbafa9",
    "menu.svg": "eabd3ed558abc27b6110f0988409f34d72d58794fb759e7712f4bbbce518f329",
    "nas.svg": "b77135102e25d249588758ff2526751410c52125b8fc6e51f8e400a96a235b12",
    "network.svg": "62be6d40e103951d0cdd570721003b40438904e5abcec092faa17ce4d0c909f5",
    "password.svg": "5a462e97891e510ca6052d63592ab49088d60471cf1e39a4121a5d8e80b364ce",
    "ring.svg": "10c53417e84953ace33fb8f319fc1a6666c82ac93a9583be703b2e08e46671bb",
    "services.svg": "c9737a3804921110fe8ee50885b8eca4cc0ae44b7f03c18f76cb25de1be6a3f8",
    "statistics.svg": "b28e62351a1ce109e1cf95a084a368ab9960acb0e6d4c4b530d772e22b579758",
    "status.svg": "15e619046b9978dc07fe4fdfe22017c7f8308f602c465f9ef2d10b1588b23056",
    "system.svg": "9a4ba31ff4198c88ecfdc830222eab1c1c1f277525ee444be586696eb3202921",
    "transfer.svg": "12dbce023af0adbaed17e1e9bae8b60f7ee44873fbd5a9439b22a9cce7a78a0c",
    "user.svg": "cea5a7abb5b4c032ba3859fdc444b0f7ac35d179714b76cb836122870ccac9b7",
    "vpn.svg": "88ef1be3fa56516c002c6a9eeb85f5a20853efc0e9d984fbaf5c62acfa0c9e3d",
}

NEW_ICONS = {
    "asterisk.svg": ("asterisk.svg", "977b9645f790735f60f99374928fcff8b157241fa7c6dc483572edb248901b71"),
    "bandwidth_monitor.svg": ("chart-line.svg", "94260924de8c39dfc610066286c1a911ea1f4ab7aab46fc1839305c85111668e"),
    "check.svg": ("check.svg", "ae6a57dfbc8eee47f2a5d5bcebd2ac5473a88377113f90f22faba57900ad8ecf"),
    "close.svg": ("x.svg", "914c971692b68aa89e9970fc1d493572f71fe5f6a0f621898f0b7759916c6b7a"),
    "control.svg": ("sliders-horizontal.svg", "0b60024c856be04ccfd52c1e3e2cad9062e3d755a50794f14df3a099040cc7bd"),
    "default.svg": ("package.svg", "0161483df758a12db6f3d8b1814fb2340d2bc014ccd0711c3a2efbd90a478f1f"),
    "delete.svg": ("trash-2.svg", "dc4fbee4594b53cd7a603316dded04b28fb9f21e6ccbd20b0435ce6187bc789f"),
    "docker.svg": ("container.svg", "362bf6bf8f9f54e0b6b9dee0a3d1dce924fed0c170e3958e31104c5590f2d6c6"),
    "edit.svg": ("pencil.svg", "b93eb8024b5fb222b768d63cfc57e261cb73f2e2e948bce19ca03e1d49aaa985"),
    "heart.svg": ("heart.svg", "4ab916981f9347cef02b61ddbd009cb7ee8bf21ba476ab77c56dd1ac2dcad2d2"),
    "hello-world.svg": ("globe.svg", "2e19a5d8d448f3c2d925bc5a5125ecf4b3c9fb9bd163127ff5467fe3adff8908"),
    "help.svg": ("circle-question-mark.svg", "9e5cfe90dd5803cb35140e93babf108c0d963d02b64cf694a63a17f94132467b"),
    "loading.svg": ("loader.svg", "d1cc197cbf9ea3fc2858b0780ffce23a614ff9bfcd46cdd1c8a76b24e553d4fb"),
    "logout.svg": ("log-out.svg", "798933ca1d9687c4616f8e48678a97610f8202e105ef94d14f84e54d6bb1b0f7"),
    "menu.svg": ("menu.svg", "e936df5183a0cbcef2dd3a9eb77070b7f6dfd171db87e03bddce32f247c4907b"),
    "nas.svg": ("hard-drive.svg", "484fd14dee609c486fca6192d429138790397ab54b9af73dceb29c14b1d60cf8"),
    "network.svg": ("network.svg", "4f0a848cf2a8eb105cf2a0895a0f686b43dd9772f744951e8d9b7f91948b3f53"),
    "password.svg": ("lock.svg", "da136f872b7d826fd97d6c8bebad383404c4875baea6a8483a689914df4907dc"),
    "ring.svg": ("loader-circle.svg", "8b13f0b7c8f1b7476dd6f687d161e7d2cbc064e9d777de8bc5186b9125280249"),
    "services.svg": ("cog.svg", "9ffebb280a0662b3a623815b86b51205b6e802973e92625e27f97341d0dbd800"),
    "statistics.svg": ("chart-column.svg", "dc585a4f846acba27017a5392018c4774401a6bee7881c716a6a4ea6c07b812d"),
    "status.svg": ("layout-dashboard.svg", "e466d71e95ed96f207d3397bb8dd8ea7607d83743b9f7cc76bdef492366f6495"),
    "system.svg": ("settings.svg", "f53364f0f4a980cc89e6699787fc96bcfef8b3c07d034ed76c0aeddbc84111f9"),
    "transfer.svg": ("arrow-left-right.svg", "7ef502fb3ba6e10ac09a82f7eaeac82c6af626d486495cf5ec35a7dab1e321f1"),
    "user.svg": ("user.svg", "dcbeefd506099cfbe398f43c7873a582ef4daba18e804b5064034b85b54b00be"),
    "vpn.svg": ("shield.svg", "c810828cbc296bdd2a8f6a5fac0dbd232bd740773704b5d95e987351c77d3149"),
}


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def checked(path: Path, digest: str) -> bytes:
    if path.is_symlink() or not path.is_file():
        raise ValueError(f"Missing or unsafe icon asset: {path}")
    data = path.read_bytes()
    actual = sha256_bytes(data)
    if actual != digest:
        raise ValueError(f"Icon asset changed: {path.name} (got {actual}, expected {digest})")
    return data


def stage(theme_dir: Path) -> None:
    icons_dir = theme_dir / "htdocs/luci-static/argon/icon"
    if not icons_dir.is_dir() or icons_dir.resolve() != theme_dir.resolve() / "htdocs/luci-static/argon/icon":
        raise ValueError("Unexpected Argon icon directory")

    # 1. Verify all 26 legacy argon.woff2-derived SVGs match pinned hashes before replacing
    for name, old_sha in OLD_ICONS.items():
        checked(icons_dir / name, old_sha)

    # 2. Load and verify all 26 replacement Lucide SVGs + Lucide ISC/MIT license
    replacements = {
        name: checked(ROOT / "branding/argon-icons" / name, new_sha)
        for name, (_, new_sha) in NEW_ICONS.items()
    }
    lic_bytes = checked(ROOT / "licenses/Lucide-ISC-MIT.txt", LICENSE_SHA256)

    # 3. Write replacements and license text
    for name, svg_bytes in replacements.items():
        (icons_dir / name).write_bytes(svg_bytes)
    (icons_dir / "Lucide-LICENSE.txt").write_bytes(lic_bytes)

    # 4. Update icon provenance metadata to reflect Lucide replacement honestly
    manifest = {
        "source": f"lucide-static@{LUCIDE_VERSION}",
        "sourceTarballSha256": LUCIDE_TARBALL_SHA256,
        "license": "ISC (with MIT for Feather-derived icons; see Lucide-LICENSE.txt)",
        "legacyFontIconsRemoved": True,
        "retainedArgonOriginals": ["chevron-down.svg", "chevron-right.svg", "copy.svg", "download.svg"],
        "replacedCount": len(NEW_ICONS),
        "icons": [
            {"file": name, "lucideIcon": lucide_name, "sha256": sha}
            for name, (lucide_name, sha) in sorted(NEW_ICONS.items())
        ],
    }
    (icons_dir / "font-icons.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8", newline="\n"
    )
    (icons_dir / "README.md").write_text(
        "# Argon SVG Icons (CeylonWRT Remediated)\n\n"
        f"All 26 icons previously exported from legacy `argon.woff2` have been replaced with\n"
        f"verified open-source SVGs from `lucide-static@{LUCIDE_VERSION}` (ISC License, with\n"
        "MIT terms for Feather-derived icons; full text in `Lucide-LICENSE.txt`).\n\n"
        "`chevron-down.svg`, `chevron-right.svg`, `copy.svg`, and `download.svg` are retained\n"
        "unmodified from upstream `luci-theme-argon` (Apache-2.0).\n",
        encoding="utf-8",
        newline="\n",
    )

    # 5. Assert zero legacy argon.woff2 SVG digests remain anywhere under theme_dir
    forbidden = set(OLD_ICONS.values())
    for p in theme_dir.rglob("*.svg"):
        if p.is_file() and not p.is_symlink() and sha256_bytes(p.read_bytes()) in forbidden:
            raise ValueError(f"Legacy argon.woff2 icon digest still present: {p}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: stage-argon-icons.py ARGON_THEME_DIR")
    stage(Path(sys.argv[1]))
    print("Staged 26 Lucide SVG icons and license notice into Argon theme.")
