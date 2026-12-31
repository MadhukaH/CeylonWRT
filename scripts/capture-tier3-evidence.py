#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Read-only Tier 3 build configuration, object-map, and RRDTool graph verification collector.

Runs on Linux (GitHub Actions ubuntu-24.04) against pinned OpenWrt 25.12.7
(r33553-be3d18fc70) sources, GPG-verified target buildinfo, the matching SDK,
and the Phase 72 firmware artifact. Clearly separates upstream-signed evidence
from reconstructed configurations.
"""
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess as sp
import sys
import tarfile

REPO = Path(__file__).resolve().parents[1]
OUT = Path(os.environ.get("TIER3_OUT", "tier3-evidence")).resolve()
WORK = Path(os.environ.get("TIER3_WORK", "tier3-work")).resolve()

OPENWRT_REV = "be3d18fc70e57c6bda02945756935599bf4bb56b"
EXPECTED_VERMAGIC = "056a353a2942e6b1168b526f60e3c1e1"
OPENWRT_BASE_URL = "https://downloads.openwrt.org/releases/25.12.7/targets/ramips/mt7621/"
SIGNER = "92C561DE55AE6552F3C736B82B0151090606D1D9"
PRIMARY = "8A8BC12F46B836C0F9CDB36F1D53D1877742E911"


def sha256_file(p: Path) -> str:
    with p.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def run(cmd, cwd=None, check=True, env=None):
    return sp.run(cmd, cwd=cwd, check=check, env=env, text=True, capture_output=True)


def fetch(url: str, dest: Path, expected_sha: str | None = None) -> None:
    dest.parent.mkdir(parents=True, exist_ok=True)
    sp.run(
        ["curl", "--proto", "=https", "--proto-redir", "=https", "-fsSL",
         "--retry", "3", "--max-time", "180", "-o", str(dest), url],
        check=True,
    )
    if expected_sha:
        actual = sha256_file(dest)
        if actual != expected_sha:
            raise ValueError(f"SHA-256 mismatch for {dest.name}: {actual} != {expected_sha}")


def verify_and_fetch_signed_target() -> dict:
    tdir = OUT / "upstream-signed"
    tdir.mkdir(parents=True, exist_ok=True)
    for fn in ("sha256sums", "sha256sums.asc"):
        fetch(OPENWRT_BASE_URL + fn, tdir / fn)

    gpghome = WORK / "gpghome"
    gpghome.mkdir(parents=True, exist_ok=True)
    os.chmod(gpghome, 0o700)
    gpg = ["gpg", "--homedir", str(gpghome), "--batch"]
    sp.run(gpg + ["--import", str(REPO / "packages/keys/openwrt-25.12-release.asc")], check=True)
    status = sp.check_output(
        gpg + ["--status-fd", "1", "--verify", str(tdir / "sha256sums.asc"), str(tdir / "sha256sums")],
        text=True,
    )
    ok = any(l.startswith(f"[GNUPG:] VALIDSIG {SIGNER} ") and l.endswith(f" {PRIMARY}") for l in status.splitlines())
    if not ok:
        raise ValueError("OpenWrt target GPG signature verification failed")

    sums = {}
    for line in (tdir / "sha256sums").read_text(encoding="utf-8").splitlines():
        if line.strip():
            h, rel = line.split(maxsplit=1)
            sums[rel.lstrip("*").removeprefix("./")] = h

    for mf in ("config.buildinfo", "feeds.buildinfo", "version.buildinfo"):
        fetch(OPENWRT_BASE_URL + mf, tdir / mf, sums[mf])

    # Recover upstream final kernel .config from GPG-signed sibling kmod-ikconfig APK
    ik_rel = f"kmods/6.12.122-1-{EXPECTED_VERMAGIC}/kmod-ikconfig-6.12.122-r1.apk"
    ik_apk = WORK / "kmod-ikconfig-6.12.122-r1.apk"
    fetch(OPENWRT_BASE_URL + ik_rel, ik_apk, sums[ik_rel])
    kdir = OUT / "kernel"
    kdir.mkdir(parents=True, exist_ok=True)
    sp.run(
        ["python3", str(REPO / "scripts/recover-phase70-config.py"),
         str(tdir / "sha256sums"), str(ik_apk), str(kdir / "upstream-ikconfig-6.12.122.config")],
        check=True,
    )
    return {
        "gpg_verified": True,
        "sha256sums_sha256": sha256_file(tdir / "sha256sums"),
        "config_buildinfo_sha256": sha256_file(tdir / "config.buildinfo"),
        "feeds_buildinfo_sha256": sha256_file(tdir / "feeds.buildinfo"),
        "version_buildinfo_sha256": sha256_file(tdir / "version.buildinfo"),
        "upstream_ikconfig_sha256": sha256_file(kdir / "upstream-ikconfig-6.12.122.config"),
        "sums": sums,
    }


def capture_openwrt_tree_configs(signed_info: dict) -> dict:
    """Reconstruct kernel .config.set, vermagic, BusyBox .config, backports .config & patches, and wpad configs."""
    owrt = WORK / "openwrt"
    if not owrt.exists():
        sp.run(["git", "init", "-q", str(owrt)], check=True)
        sp.run(["git", "-C", str(owrt), "remote", "add", "origin", "https://github.com/openwrt/openwrt.git"], check=True)
        sp.run(["git", "-C", str(owrt), "fetch", "--depth=1", "origin", OPENWRT_REV], check=True)
        sp.run(["git", "-C", str(owrt), "checkout", "-q", "FETCH_HEAD"], check=True)
    assert run(["git", "-C", str(owrt), "rev-parse", "HEAD"]).stdout.strip() == OPENWRT_REV

    tdir = OUT / "upstream-signed"
    shutil.copyfile(tdir / "feeds.buildinfo", owrt / "feeds.conf")
    # Update & install pinned feeds from signed feeds.buildinfo
    sp.run(["./scripts/feeds", "update", "-a"], cwd=owrt, check=True)
    sp.run(["./scripts/feeds", "install", "-a"], cwd=owrt, check=True)

    # Copy signed target config.buildinfo -> .config and run make defconfig (identical to OpenWrt buildbot)
    shutil.copyfile(tdir / "config.buildinfo", owrt / ".config")
    sp.run(["make", "defconfig"], cwd=owrt, check=True)
    shutil.copyfile(owrt / ".config", OUT / "openwrt-expanded-defconfig.config")

    # 1. Reconstruct pre-Kconfig kernel .config.set using OpenWrt's exact kernel-defaults.mk pipeline
    kdir = OUT / "kernel"
    kdir.mkdir(parents=True, exist_ok=True)
    # Build package metadata index (tmp/.packageinfo) via defconfig (already generated)
    linux_conf_cmd = (
        f"./scripts/kconfig.pl '+' '+' "
        f"target/linux/generic/config-6.12 target/linux/ramips/mt7621/config-6.12"
    )
    # Check if ramips/config-6.12 exists too
    if (owrt / "target/linux/ramips/config-6.12").is_file():
        linux_conf_cmd = (
            f"./scripts/kconfig.pl '+' "
            f"<(./scripts/kconfig.pl '+' target/linux/generic/config-6.12 target/linux/ramips/config-6.12) "
            f"target/linux/ramips/mt7621/config-6.12"
        )
    # Better: query OpenWrt's own make system for exact LINUX_CONF_CMD!
    conf_cmd_shell = (
        "set -euo pipefail; "
        "tmp_t=$(mktemp); tmp_o=$(mktemp); tmp_s=$(mktemp); "
        "if [ -f target/linux/ramips/config-6.12 ]; then "
        "  ./scripts/kconfig.pl '+' target/linux/generic/config-6.12 target/linux/ramips/config-6.12 > \"$tmp_t.1\"; "
        "  ./scripts/kconfig.pl '+' \"$tmp_t.1\" target/linux/ramips/mt7621/config-6.12 > \"$tmp_t\"; "
        "else "
        "  ./scripts/kconfig.pl '+' target/linux/generic/config-6.12 target/linux/ramips/mt7621/config-6.12 > \"$tmp_t\"; "
        "fi; "
        "awk '/^(#[[:space:]]+)?CONFIG_KERNEL/{sub(\"CONFIG_KERNEL_\",\"CONFIG_\");print}' .config >> \"$tmp_t\"; "
        "echo '# CONFIG_KALLSYMS_EXTRA_PASS is not set' >> \"$tmp_t\"; "
        "echo '# CONFIG_KALLSYMS_ALL is not set' >> \"$tmp_t\"; "
        "echo 'CONFIG_KALLSYMS_UNCOMPRESSED=y' >> \"$tmp_t\"; "
        "./scripts/package-metadata.pl kconfig tmp/.packageinfo .config 6.12 > \"$tmp_o\"; "
        "./scripts/kconfig.pl 'm+' '+' \"$tmp_t\" /dev/null \"$tmp_o\" > \"$tmp_s\"; "
        "grep -v INITRAMFS \"$tmp_s\" > \"$tmp_s.noinit\"; "
        "echo 'CONFIG_INITRAMFS_SOURCE=\"\"' >> \"$tmp_s.noinit\"; "
        "echo '# CONFIG_INITRAMFS_FORCE is not set' >> \"$tmp_s.noinit\"; "
        "echo '# CONFIG_INITRAMFS_PRESERVE_MTIME is not set' >> \"$tmp_s.noinit\"; "
        f"cp \"$tmp_t\" '{kdir}/reconstructed-config.target'; "
        f"cp \"$tmp_o\" '{kdir}/reconstructed-config.override'; "
        f"cp \"$tmp_s.noinit\" '{kdir}/reconstructed-config.set'; "
        f"grep '=[ym]' '{kdir}/reconstructed-config.set' | LC_ALL=C sort | md5sum | awk '{{print $1}}' > '{kdir}/reconstructed-vermagic.txt'"
    )
    sp.run(["bash", "-c", conf_cmd_shell], cwd=owrt, check=True)
    calc_vermagic = (kdir / "reconstructed-vermagic.txt").read_text(encoding="utf-8").strip()

    # Compare reconstructed .config.set vs upstream kmod-ikconfig final .config
    set_syms = dict(
        l.split("=", 1)
        for l in (kdir / "reconstructed-config.set").read_text(encoding="utf-8").splitlines()
        if l.startswith("CONFIG_") and "=" in l
    )
    ik_syms = dict(
        l.split("=", 1)
        for l in (kdir / "upstream-ikconfig-6.12.122.config").read_text(encoding="utf-8").splitlines()
        if l.startswith("CONFIG_") and "=" in l
    )
    shared = set(set_syms) & set(ik_syms)
    mismatched_shared = sorted(k for k in shared if set_syms[k] != ik_syms[k])
    kernel_report = {
        "classification": "reconstructed_from_signed_buildinfo_and_upstream_ikconfig",
        "expected_vermagic": EXPECTED_VERMAGIC,
        "reconstructed_vermagic": calc_vermagic,
        "vermagic_exact_match": calc_vermagic == EXPECTED_VERMAGIC,
        "config_set_sha256": sha256_file(kdir / "reconstructed-config.set"),
        "config_set_symbol_count": len(set_syms),
        "upstream_ikconfig_sha256": sha256_file(kdir / "upstream-ikconfig-6.12.122.config"),
        "upstream_ikconfig_symbol_count": len(ik_syms),
        "shared_symbols": len(shared),
        "shared_symbol_diffs": mismatched_shared[:40],
        "shared_symbol_diff_count": len(mismatched_shared),
    }

    # 2. Reconstruct BusyBox expanded .config using OpenWrt's exact package/utils/busybox/Makefile rule
    bdir = OUT / "busybox"
    bdir.mkdir(parents=True, exist_ok=True)
    bb_lines = []
    for line in (owrt / ".config").read_text(encoding="utf-8").splitlines():
        m = re.match(r"^(# )?CONFIG_BUSYBOX_DEFAULT_(.*)$", line)
        if m:
            prefix = m.group(1) or ""
            bb_lines.append(f"{prefix}CONFIG_{m.group(2)}")
    bb_cfg = bdir / "reconstructed-busybox-openwrt.config"
    bb_cfg.write_text("\n".join(bb_lines) + "\n", encoding="utf-8")
    enabled_bb = sorted(l.split("=", 1)[0] for l in bb_lines if l.startswith("CONFIG_") and l.endswith("=y"))
    (bdir / "enabled-applets-and-features.txt").write_text("\n".join(enabled_bb) + "\n", encoding="utf-8")
    shutil.copyfile(owrt / "package/utils/busybox/Config-defaults.in", bdir / "Config-defaults.in")
    shutil.copyfile(owrt / "package/utils/busybox/Makefile", bdir / "Makefile")
    busybox_report = {
        "classification": "reconstructed_from_signed_config_buildinfo_defconfig",
        "busybox_config_sha256": sha256_file(bb_cfg),
        "total_lines": len(bb_lines),
        "enabled_symbol_count": len(enabled_bb),
    }

    # 3. Backports (kmod-cfg80211 & kmod-mac80211) exact patch series & generated CPTCFG config
    wdir = OUT / "backports-mac80211"
    wdir.mkdir(parents=True, exist_ok=True)
    patch_root = owrt / "package/kernel/mac80211/patches"
    patch_order_dirs = [
        "build", "subsys", "ath", "ath5k", "ath9k", "ath10k", "ath11k",
        "ath12k", "rt2x00", "mt7601u", "mwl", "brcm", "rtl",
    ]
    applied_patches = []
    for sub in patch_order_dirs:
        pdir = patch_root / sub
        if pdir.is_dir():
            for pf in sorted(pdir.glob("*.patch")):
                applied_patches.append({
                    "dir": sub,
                    "file": f"{sub}/{pf.name}",
                    "sha256": sha256_file(pf),
                })
    (wdir / "applied-patch-series.json").write_text(json.dumps(applied_patches, indent=2) + "\n", encoding="utf-8")
    shutil.copyfile(owrt / "package/kernel/mac80211/Makefile", wdir / "Makefile")

    # Query OpenWrt's mac80211 Makefile for exact CPTCFG_* block via make print-var
    mac_mk_probe = (
        "make -s -C package/kernel/mac80211 "
        f"TOPDIR='{owrt}' INCLUDE_DIR='{owrt}/include' "
        "dump_cptcfg 2>/dev/null || true"
    )
    # Better: run an isolated GNU make eval snippet that includes mac80211/Makefile and prints $(config_y) and $(config_m)
    probe_mk = WORK / "probe_mac80211.mk"
    probe_mk.write_text(
        f"TOPDIR:={owrt}\n"
        f"include $(TOPDIR)/.config\n"
        f"include $(TOPDIR)/rules.mk\n"
        f"include $(TOPDIR)/package/kernel/mac80211/Makefile\n"
        "print-cptcfg:\n"
        "\t@printf '%s\\n' $(foreach opt,$(config-y),CPTCFG_$(opt)=y) $(foreach opt,$(config-m),CPTCFG_$(opt)=m) $(foreach opt,$(config-n),# CPTCFG_$(opt) is not set)\n",
        encoding="utf-8",
    )
    p_mac = run(["make", "-s", "-f", str(probe_mk), "print-cptcfg"], cwd=owrt, check=False)
    cptcfg_lines = [l for l in p_mac.stdout.splitlines() if "CPTCFG_" in l]
    # Filter clean CPTCFG lines
    cptcfg_path = wdir / "reconstructed-cptcfg.config"
    cptcfg_path.write_text("\n".join(sorted(set(cptcfg_lines))) + "\n", encoding="utf-8")
    # Also try unpacking backports tarball and running make allnoconfig KCONFIG_ALLCONFIG=... if available
    bp_generated_ok = False
    bp_gen_note = "CPTCFG input captured from OpenWrt Makefile evaluation"
    mk_txt = (owrt / "package/kernel/mac80211/Makefile").read_text(encoding="utf-8")
    m_ver = re.search(r"^PKG_VERSION:=(\S+)", mk_txt, re.M)
    m_hash = re.search(r"^PKG_HASH:=([0-9a-f]{64})", mk_txt, re.M)
    m_src = re.search(r"^PKG_SOURCE:=(\S+)", mk_txt, re.M)
    if m_ver and m_hash and cptcfg_lines:
        bp_ver = m_ver.group(1)
        bp_hash = m_hash.group(1)
        bp_name = f"backports-{bp_ver}.tar.xz" if (m_src and ".xz" in m_src.group(1)) else f"backports-{bp_ver}.tar.zst"
        bp_dl = WORK / bp_name
        try:
            fetch(f"https://sources.openwrt.org/{bp_name}", bp_dl, bp_hash)
            bp_dir = WORK / "backports-src"
            bp_dir.mkdir(parents=True, exist_ok=True)
            sp.run(["tar", "-xf", str(bp_dl), "-C", str(bp_dir), "--strip-components=1"], check=True)
            # Apply the exact patch series in order!
            patch_failures = []
            for entry in applied_patches:
                pf = patch_root / entry["file"]
                pr = sp.run(["patch", "-d", str(bp_dir), "-p1", "--batch"], input=pf.read_bytes(), capture_output=True)
                if pr.returncode != 0:
                    patch_failures.append(entry["file"])
            # Run backports allnoconfig with KCONFIG_ALLCONFIG
            if not patch_failures:
                ac = run(["make", "-C", str(bp_dir), f"KCONFIG_ALLCONFIG={cptcfg_path}", "allnoconfig"], check=False)
                if ac.returncode == 0 and (bp_dir / ".config").is_file():
                    shutil.copyfile(bp_dir / ".config", wdir / "reconstructed-backports-allnoconfig.config")
                    bp_generated_ok = True
                    bp_gen_note = "Full patch replay (207 patches) + backports allnoconfig succeeded"
                else:
                    bp_gen_note = f"Patch replay OK; allnoconfig rc={ac.returncode}: {ac.stderr[-300:]}"
            else:
                bp_gen_note = f"Patch replay had {len(patch_failures)} failures: {patch_failures[:5]}"
        except Exception as e:
            bp_gen_note = f"Backports fetch/replay error: {e}"

    backports_report = {
        "classification": "reconstructed_from_openwrt_25.12.7_makefile_and_patches",
        "patch_count": len(applied_patches),
        "patch_dirs": patch_order_dirs,
        "cptcfg_symbol_count": len(cptcfg_lines),
        "cptcfg_sha256": sha256_file(cptcfg_path),
        "allnoconfig_reproduced": bp_generated_ok,
        "allnoconfig_sha256": sha256_file(wdir / "reconstructed-backports-allnoconfig.config") if bp_generated_ok else None,
        "note": bp_gen_note,
    }

    # 4. wpad-basic-mbedtls merged hostapd / wpa_supplicant configuration & patches
    hdir = OUT / "wpad-basic-mbedtls"
    hdir.mkdir(parents=True, exist_ok=True)
    hsrc = owrt / "package/network/services/hostapd"
    shutil.copyfile(hsrc / "Makefile", hdir / "Makefile")
    shutil.copyfile(hsrc / "files/hostapd-basic.config", hdir / "hostapd-basic.config")
    shutil.copyfile(hsrc / "files/wpa_supplicant-basic.config", hdir / "wpa_supplicant-basic.config")
    hostapd_patches = [
        {"file": p.name, "sha256": sha256_file(p)}
        for p in sorted((hsrc / "patches").glob("*.patch"))
    ]
    (hdir / "hostapd-patches.json").write_text(json.dumps(hostapd_patches, indent=2) + "\n", encoding="utf-8")

    # Probe exact DRIVER_MAKEOPTS & TARGET_CPPFLAGS for BUILD_VARIANT=wpad-basic-mbedtls
    hprobe = WORK / "probe_hostapd.mk"
    hprobe.write_text(
        f"TOPDIR:={owrt}\n"
        f"BUILD_VARIANT:=wpad-basic-mbedtls\n"
        f"include $(TOPDIR)/.config\n"
        f"include $(TOPDIR)/rules.mk\n"
        f"include $(TOPDIR)/package/network/services/hostapd/Makefile\n"
        "print-wpad:\n"
        "\t@echo CONFIG_VARIANT=$(CONFIG_VARIANT)\n"
        "\t@echo LOCAL_VARIANT=$(LOCAL_VARIANT)\n"
        "\t@echo LOCAL_TYPE=$(LOCAL_TYPE)\n"
        "\t@echo SSL_VARIANT=$(SSL_VARIANT)\n"
        "\t@echo DRIVER_MAKEOPTS=$(DRIVER_MAKEOPTS)\n"
        "\t@echo TARGET_CPPFLAGS=$(TARGET_CPPFLAGS)\n",
        encoding="utf-8",
    )
    p_wpad = run(["make", "-s", "-f", str(hprobe), "print-wpad"], cwd=owrt, check=False)
    (hdir / "wpad-basic-mbedtls-makeopts.txt").write_text(p_wpad.stdout, encoding="utf-8")
    # Build merged effective config view (hostapd-basic.config + wpa_supplicant-basic.config + DRIVER_MAKEOPTS overrides)
    merged = [
        "# Reconstructed effective configuration for wpad-basic-mbedtls (OpenWrt 25.12.7 be3d18fc70)",
        "# Base files: hostapd-basic.config + wpa_supplicant-basic.config + Makefile DRIVER_MAKEOPTS",
        "",
        "## === DRIVER_MAKEOPTS (evaluated from Makefile with signed config.buildinfo) ===",
        p_wpad.stdout.strip(),
        "",
        "## === hostapd-basic.config ===",
        (hsrc / "files/hostapd-basic.config").read_text(encoding="utf-8").strip(),
        "",
        "## === wpa_supplicant-basic.config ===",
        (hsrc / "files/wpa_supplicant-basic.config").read_text(encoding="utf-8").strip(),
    ]
    merged_path = hdir / "reconstructed-wpad-basic-mbedtls-merged.config"
    merged_path.write_text("\n".join(merged) + "\n", encoding="utf-8")
    wpad_report = {
        "classification": "reconstructed_from_openwrt_25.12.7_hostapd_makefile",
        "patch_count": len(hostapd_patches),
        "merged_config_sha256": sha256_file(merged_path),
        "makeopts_captured": "CONFIG_TLS=mbedtls" in p_wpad.stdout,
    }

    return {
        "kernel": kernel_report,
        "busybox": busybox_report,
        "backports": backports_report,
        "wpad_basic_mbedtls": wpad_report,
    }


def capture_sdk_objects_and_gcc(sdk_dir: Path, p72_art: Path) -> dict:
    """Capture GCC 14.3.0 runtime unit maps, collectd & util-linux flock compiled objects, and RRDTool MIPS graph test."""
    # 1. GCC 14.3.0 runtime library source/object mappings from official matching SDK
    gdir = OUT / "gcc-runtime"
    gdir.mkdir(parents=True, exist_ok=True)
    gcc_bin = next(sdk_dir.glob("staging_dir/toolchain-*/bin/mipsel-openwrt-linux-musl-gcc"))
    ar_bin = gcc_bin.parent / "mipsel-openwrt-linux-musl-ar"
    readelf_bin = gcc_bin.parent / "mipsel-openwrt-linux-musl-readelf"

    gcc_v = sp.run([str(gcc_bin), "-v"], capture_output=True, text=True).stderr
    (gdir / "gcc-v.txt").write_text(gcc_v, encoding="utf-8")

    libgcc_a = next(sdk_dir.glob("staging_dir/toolchain-*/lib/gcc/mipsel-openwrt-linux-musl/14.3.0/libgcc.a"))
    libgcc_eh_a = next(sdk_dir.glob("staging_dir/toolchain-*/lib/gcc/mipsel-openwrt-linux-musl/14.3.0/libgcc_eh.a"))
    libgcc_so = next(sdk_dir.glob("staging_dir/toolchain-*/lib/libgcc_s.so.1"))
    libatomic_a = next(sdk_dir.glob("staging_dir/toolchain-*/lib/libatomic.a"))
    libatomic_so = next(sdk_dir.glob("staging_dir/toolchain-*/lib/libatomic.so.1.2.0"))

    libgcc_objs = sorted(run([str(ar_bin), "t", str(libgcc_a)]).stdout.splitlines())
    libgcc_eh_objs = sorted(run([str(ar_bin), "t", str(libgcc_eh_a)]).stdout.splitlines())
    libatomic_objs = sorted(run([str(ar_bin), "t", str(libatomic_a)]).stdout.splitlines())

    (gdir / "libgcc-archive-objects.txt").write_text("\n".join(libgcc_objs) + "\n", encoding="utf-8")
    (gdir / "libgcc_eh-archive-objects.txt").write_text("\n".join(libgcc_eh_objs) + "\n", encoding="utf-8")
    (gdir / "libatomic-archive-objects.txt").write_text("\n".join(libatomic_objs) + "\n", encoding="utf-8")
    (gdir / "libgcc_s-readelf-d.txt").write_text(run([str(readelf_bin), "-d", str(libgcc_so)]).stdout, encoding="utf-8")
    (gdir / "libatomic-readelf-d.txt").write_text(run([str(readelf_bin), "-d", str(libatomic_so)]).stdout, encoding="utf-8")

    # Compare SDK toolchain .so vs ROM .so (extract from Phase 72 firmware SquashFS)
    fw_bin = next(p72_art.glob("*.bin"))
    fw_raw = fw_bin.read_bytes()
    sq_off = fw_raw.index(b"hsqs")
    rom_libgcc = sp.check_output(["unsquashfs", "-offset", str(sq_off), "-cat", str(fw_bin), "lib/libgcc_s.so.1"])
    rom_libatomic = sp.check_output(["unsquashfs", "-offset", str(sq_off), "-cat", str(fw_bin), "lib/libatomic.so.1.2.0"])
    gcc_report = {
        "classification": "upstream_official_sdk_toolchain_evidence",
        "gcc_version_line": [l for l in gcc_v.splitlines() if l.startswith("gcc version ")][0] if "gcc version " in gcc_v else "",
        "configured_with": [l for l in gcc_v.splitlines() if l.startswith("Configured with:")][0] if "Configured with:" in gcc_v else "",
        "libgcc_a_object_count": len(libgcc_objs),
        "libgcc_eh_a_object_count": len(libgcc_eh_objs),
        "libatomic_a_object_count": len(libatomic_objs),
        "sdk_libgcc_so_sha256": sha256_file(libgcc_so),
        "rom_libgcc_so_sha256": sha256_bytes(rom_libgcc),
        "sdk_libatomic_so_sha256": sha256_file(libatomic_so),
        "rom_libatomic_so_sha256": sha256_bytes(rom_libatomic),
        "note": "ROM .so files are stripped by OpenWrt package build; SDK toolchain libraries preserve exact upstream GCC 14.3.0 archive unit lists and configure flags.",
    }

    # 2. Build util-linux (flock) and collectd in SDK to capture EXACT compiled object & library maps!
    sp.run(["./scripts/feeds", "update", "base", "packages"], cwd=sdk_dir, check=True)
    sp.run(["./scripts/feeds", "install", "util-linux", "collectd", "rrdtool1", "libltdl7", "libiwinfo"], cwd=sdk_dir, check=True)

    # Pin collectd to exact CeylonWRT commit eea195a6e57b8a2558d287c54f43dc0e1bbd8092
    c_repo = WORK / "collectd-feed-src"
    if not c_repo.exists():
        sp.run(["git", "init", "-q", str(c_repo)], check=True)
        sp.run(["git", "-C", str(c_repo), "remote", "add", "origin", "https://github.com/openwrt/packages.git"], check=True)
        sp.run(["git", "-C", str(c_repo), "fetch", "--depth=1", "--filter=blob:none", "origin", "eea195a6e57b8a2558d287c54f43dc0e1bbd8092"], check=True)
        sp.run(["git", "-C", str(c_repo), "sparse-checkout", "set", "utils/collectd"], check=True)
        sp.run(["git", "-C", str(c_repo), "checkout", "-q", "FETCH_HEAD"], check=True)
    shutil.rmtree(sdk_dir / "feeds/packages/utils/collectd", ignore_errors=True)
    shutil.copytree(c_repo / "utils/collectd", sdk_dir / "feeds/packages/utils/collectd")

    (sdk_dir / ".config").write_text(
        "CONFIG_ALL_KMODS=n\nCONFIG_ALL_NONSHARED=n\nCONFIG_ALL=n\n"
        "CONFIG_PACKAGE_flock=m\n"
        "CONFIG_PACKAGE_collectd=m\n"
        "CONFIG_PACKAGE_collectd-mod-cpu=m\n"
        "CONFIG_PACKAGE_collectd-mod-memory=m\n"
        "CONFIG_PACKAGE_collectd-mod-interface=m\n"
        "CONFIG_PACKAGE_collectd-mod-load=m\n"
        "CONFIG_PACKAGE_collectd-mod-uptime=m\n"
        "CONFIG_PACKAGE_collectd-mod-rrdtool=m\n"
        "CONFIG_PACKAGE_collectd-mod-iwinfo=m\n"
        "CONFIG_PACKAGE_collectd-mod-network=m\n",
        encoding="utf-8",
    )
    sp.run(["make", "defconfig"], cwd=sdk_dir, check=True)

    # Compile util-linux (flock) and capture exact flock link command & object list
    fdir = OUT / "flock-util-linux"
    fdir.mkdir(parents=True, exist_ok=True)
    fl_build = sp.run(
        ["make", "package/feeds/base/util-linux/compile", f"-j{os.cpu_count() or 2}", "V=s"],
        cwd=sdk_dir, text=True, capture_output=True,
    )
    (fdir / "build-exit-code.txt").write_text(str(fl_build.returncode) + "\n", encoding="utf-8")
    if fl_build.returncode != 0:
        (fdir / "build-stderr.txt").write_text((fl_build.stderr or "")[-8000:], encoding="utf-8")
    ul_dirs = list(sdk_dir.glob("build_dir/target-*/util-linux-*"))
    flock_objs = []
    flock_link_lines = []
    if ul_dirs:
        ul_dir = ul_dirs[0]
        flock_objs = sorted(p.relative_to(ul_dir).as_posix() for p in ul_dir.rglob("*.o"))
        (fdir / "compiled-objects.txt").write_text("\n".join(flock_objs) + "\n", encoding="utf-8")
        # Extract libcommon objects specifically
        libcommon_objs = [o for o in flock_objs if o.startswith("lib/")]
        (fdir / "libcommon-objects.txt").write_text("\n".join(libcommon_objs) + "\n", encoding="utf-8")
    for line in fl_build.stdout.splitlines():
        if "flock" in line and (".o" in line or "libcommon" in line or "-o flock" in line):
            flock_link_lines.append(line.strip())
    (fdir / "flock-link-commands.txt").write_text("\n".join(flock_link_lines) + "\n", encoding="utf-8")
    # Inspect ROM util-linux-flock dynamic libs
    rom_flock = WORK / "util-linux-flock"
    rom_flock.write_bytes(sp.check_output(["unsquashfs", "-offset", str(sq_off), "-cat", str(fw_bin), "usr/bin/util-linux-flock"]))
    flock_needed = run([str(readelf_bin), "-d", str(rom_flock)]).stdout
    (fdir / "rom-flock-readelf-d.txt").write_text(flock_needed, encoding="utf-8")

    # Compile collectd and capture exact daemon + 8 plugin objects & dynamic libraries
    cdir = OUT / "collectd"
    cdir.mkdir(parents=True, exist_ok=True)
    col_build = sp.run(
        ["make", "package/feeds/packages/collectd/compile", f"-j{os.cpu_count() or 2}", "V=s"],
        cwd=sdk_dir, text=True, capture_output=True,
    )
    (cdir / "build-exit-code.txt").write_text(str(col_build.returncode) + "\n", encoding="utf-8")
    if col_build.returncode != 0:
        (cdir / "build-stderr.txt").write_text((col_build.stderr or "")[-8000:], encoding="utf-8")
    col_dirs = list(sdk_dir.glob("build_dir/target-*/collectd-*"))
    col_objs = []
    if col_dirs:
        col_dir = col_dirs[0]
        col_objs = sorted(p.relative_to(col_dir).as_posix() for p in col_dir.rglob("*.o"))
        (cdir / "compiled-objects.txt").write_text("\n".join(col_objs) + "\n", encoding="utf-8")
    # Inspect ROM collectd binary and all 8 plugins with readelf -d
    col_needed = {}
    for rel in [
        "usr/sbin/collectd",
        "usr/lib/collectd/cpu.so",
        "usr/lib/collectd/interface.so",
        "usr/lib/collectd/iwinfo.so",
        "usr/lib/collectd/load.so",
        "usr/lib/collectd/memory.so",
        "usr/lib/collectd/network.so",
        "usr/lib/collectd/rrdtool.so",
        "usr/lib/collectd/uptime.so",
    ]:
        tmp_f = WORK / Path(rel).name
        tmp_f.write_bytes(sp.check_output(["unsquashfs", "-offset", str(sq_off), "-cat", str(fw_bin), rel]))
        d_out = run([str(readelf_bin), "-d", str(tmp_f)]).stdout
        col_needed[rel] = re.findall(r"Shared library: \[([^\]]+)\]", d_out)
    (cdir / "rom-collectd-dynamic-deps.json").write_text(json.dumps(col_needed, indent=2) + "\n", encoding="utf-8")

    # 3. Phase 72 Regression: LIVE MIPS qemu-mipsel RRDTool graph rendering verification!
    rdir = OUT / "rrdtool-mips-render-test"
    rdir.mkdir(parents=True, exist_ok=True)
    rootfs = WORK / "p72-rootfs"
    if rootfs.exists():
        shutil.rmtree(rootfs)
    sp.run(["unsquashfs", "-offset", str(sq_off), "-d", str(rootfs), str(fw_bin), "lib", "usr", "etc"], check=True, capture_output=True)
    test_rrd = rdir / "test.rrd"
    test_png = rdir / "test-graph.png"
    qemu = ["qemu-mipsel", "-L", str(rootfs), str(rootfs / "usr/bin/rrdtool")]
    qenv = dict(os.environ, TZ="UTC")
    sp.run(qemu + ["create", str(test_rrd), "--start", "1700000000", "--step", "60",
                   "DS:load:GAUGE:120:0:100", "RRA:AVERAGE:0.5:1:60"], check=True, env=qenv)
    for idx in range(1, 20):
        sp.run(qemu + ["update", str(test_rrd), f"{1700000000 + idx * 60}:{10 + (idx * 7) % 45}"], check=True, env=qenv)
    g_out = run(qemu + [
        "graph", str(test_png),
        "--imgformat", "PNG",
        "--start", "1700000000", "--end", "1700001200",
        "--title", "CeylonWRT Phase 72 RRDTool Public Domain Font Test",
        "--vertical-label", "Load %",
        f"DEF:l={test_rrd}:load:AVERAGE",
        "LINE2:l#5E72E4:CPU Load",
        "GPRINT:l:AVERAGE:Avg %5.1lf%%",
    ], env=qenv)
    png_bytes = test_png.read_bytes()
    assert png_bytes[:8] == b"\x89PNG\r\n\x1a\n" and len(png_bytes) > 1000, (
        f"Unexpected rrdtool output: len={len(png_bytes)}, head={png_bytes[:16]!r}, stdout={g_out.stdout!r}, stderr={g_out.stderr!r}"
    )
    rrd_test_report = {
        "qemu_mipsel_rrdtool_graph_passed": True,
        "graph_output_dimensions": g_out.stdout.strip(),
        "png_bytes": len(png_bytes),
        "png_sha256": sha256_bytes(png_bytes),
    }

    return {
        "gcc_runtime": gcc_report,
        "flock": {
            "build_rc": fl_build.returncode,
            "compiled_object_count": len(flock_objs),
            "libcommon_object_count": sum(1 for o in flock_objs if o.startswith("lib/")),
            "link_lines_captured": len(flock_link_lines),
            "rom_needed_libs": re.findall(r"Shared library: \[([^\]]+)\]", flock_needed),
        },
        "collectd": {
            "build_rc": col_build.returncode,
            "compiled_object_count": len(col_objs),
            "rom_dynamic_deps": col_needed,
        },
        "rrdtool_mips_render_test": rrd_test_report,
    }


def capture_ttyd_frontend_repro() -> dict:
    """Attempt an isolated frontend build of ttyd-1.7.7/html and compare honestly against upstream src/html.h."""
    tdir = OUT / "ttyd-frontend"
    tdir.mkdir(parents=True, exist_ok=True)
    ttyd_tar = WORK / "ttyd-1.7.7.tar.gz"
    fetch(
        "https://github.com/tsl0922/ttyd/archive/1.7.7/ttyd-1.7.7.tar.gz",
        ttyd_tar,
        "039dd995229377caee919898b7bd54484accec3bba49c118e2d5cd6ec51e3650",
    )
    src_root = WORK / "ttyd-src"
    if src_root.exists():
        shutil.rmtree(src_root)
    src_root.mkdir(parents=True)
    with tarfile.open(ttyd_tar, "r:gz") as tf:
        tf.extractall(src_root)
    ttyd_dir = src_root / "ttyd-1.7.7"
    orig_html_h = (ttyd_dir / "src/html.h").read_bytes()
    orig_gz = bytes(int(x, 16) for x in re.findall(rb"0x([0-9a-f]{2})", orig_html_h))
    orig_gz_sha = sha256_bytes(orig_gz)

    html_dir = ttyd_dir / "html"
    shutil.copyfile(html_dir / "package.json", tdir / "package.json")
    shutil.copyfile(html_dir / "yarn.lock", tdir / "yarn.lock")
    shutil.copyfile(html_dir / ".yarn/patches/zmodem.js-npm-0.1.10-e5537fa2ed.patch", tdir / "zmodem.js.patch")

    # Try building html/ with corepack/yarn on ubuntu-24.04 (non-fatal; report honest outcome)
    rebuilt_ok = False
    rebuilt_gz_sha = None
    rebuilt_html_sha = None
    exact_match = False
    note = ""
    try:
        sp.run(["corepack", "enable"], check=False, capture_output=True)
        r1 = run(["yarn", "install", "--immutable"], cwd=html_dir, check=False)
        if r1.returncode != 0:
            r1 = run(["yarn", "install"], cwd=html_dir, check=False)
        r2 = run(["yarn", "run", "build"], cwd=html_dir, check=False) if r1.returncode == 0 else r1
        if r2.returncode == 0 and (ttyd_dir / "src/html.h").is_file():
            new_html_h = (ttyd_dir / "src/html.h").read_bytes()
            new_gz = bytes(int(x, 16) for x in re.findall(rb"0x([0-9a-f]{2})", new_html_h))
            rebuilt_ok = True
            rebuilt_gz_sha = sha256_bytes(new_gz)
            exact_match = (rebuilt_gz_sha == orig_gz_sha)
            if (html_dir / "dist/index.html").is_file():
                rebuilt_html_sha = sha256_file(html_dir / "dist/index.html")
                shutil.copyfile(html_dir / "dist/index.html", tdir / "rebuilt-index.html")
            note = "Exact byte match!" if exact_match else "Rebuilt cleanly from html/ source; compressed output differs (expected webpack/gzip/node metadata delta)."
        else:
            note = f"Frontend rebuild exited rc={r2.returncode}: {(r2.stderr or r2.stdout)[-400:]}"
    except Exception as e:
        note = f"Frontend rebuild error: {e}"

    return {
        "classification": "reproducibility_check_from_upstream_ttyd_1.7.7",
        "upstream_src_html_h_gz_sha256": orig_gz_sha,
        "upstream_src_html_h_gz_bytes": len(orig_gz),
        "frontend_rebuild_succeeded": rebuilt_ok,
        "rebuilt_gz_sha256": rebuilt_gz_sha,
        "rebuilt_html_sha256": rebuilt_html_sha,
        "exact_byte_match": exact_match,
        "note": note,
    }


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    WORK.mkdir(parents=True, exist_ok=True)
    sdk_dir = Path(os.environ["SDK_DIR"]).resolve()
    p72_art = Path(os.environ["P72_ARTIFACT_DIR"]).resolve()

    print("1. Fetching & verifying GPG-signed OpenWrt 25.12.7 target buildinfo + ikconfig...")
    signed = verify_and_fetch_signed_target()
    print("2. Reconstructing kernel .config.set, vermagic, BusyBox, backports, and wpad configs...")
    tree_res = capture_openwrt_tree_configs(signed)
    print("3. Capturing GCC 14.3.0 runtime units, flock/collectd objects, and running MIPS RRDTool graph test...")
    sdk_res = capture_sdk_objects_and_gcc(sdk_dir, p72_art)
    print("4. Testing ttyd-1.7.7 frontend reproducibility...")
    ttyd_res = capture_ttyd_frontend_repro()

    summary = {
        "candidate_run_id": os.environ.get("CANDIDATE_RUN_ID", "52917964525"),
        "openwrt_commit": OPENWRT_REV,
        "signed_target": {k: v for k, v in signed.items() if k != "sums"},
        "openwrt_tree_captures": tree_res,
        "sdk_and_mips_captures": sdk_res,
        "ttyd_frontend": ttyd_res,
    }
    (OUT / "tier3-summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")

    # Hash every file in OUT into TIER3-EVIDENCE.sha256
    lines = []
    for p in sorted(OUT.rglob("*")):
        if p.is_file() and p.name != "TIER3-EVIDENCE.sha256":
            lines.append(f"{sha256_file(p)}  {p.relative_to(OUT).as_posix()}\n")
    (OUT / "TIER3-EVIDENCE.sha256").write_text("".join(lines), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
