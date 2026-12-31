#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# CeylonWRT - Post-Build Firmware Size, Metadata, Permissions & SquashFS Validator

set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=lib/common.sh
source "${SCRIPT_DIR}/lib/common.sh"

IMAGE_PATH="${1:-}"
DEVICE_ARG="${2:-}"
RELEASE_ARG="${3:-}"

[ -f "$IMAGE_PATH" ] || die "Usage: validate-firmware.sh <sysupgrade.bin> [device] [release]"
load_project_config "$DEVICE_ARG" "$RELEASE_ARG"

# 1. Hard flash ceiling and JFFS2 overlay headroom check (64 KiB erase-block aligned)
IMG_BYTES="$(stat -c '%s' "$IMAGE_PATH")"
IMG_KIB=$(( (IMG_BYTES + 1023) / 1024 ))
ALIGNED_KIB=$(( ((IMG_KIB + ERASE_BLOCK_KIB - 1) / ERASE_BLOCK_KIB) * ERASE_BLOCK_KIB ))
EST_OVERLAY_KIB=$(( FIRMWARE_PARTITION_KIB - ALIGNED_KIB ))

log_info "Image size: ${IMG_BYTES} bytes (${IMG_KIB} KiB, 64 KiB aligned ${ALIGNED_KIB} KiB)"
log_info "Partition ceiling: ${FIRMWARE_PARTITION_KIB} KiB | Projected writable overlay: ${EST_OVERLAY_KIB} KiB"

if [ "$IMG_BYTES" -gt "$FIRMWARE_MAX_BYTES" ]; then
    die "FAIL: Image (${IMG_BYTES} B) exceeds hard mtd4 partition limit (${FIRMWARE_MAX_BYTES} B)!"
fi

if [ "$EST_OVERLAY_KIB" -lt "$MIN_OVERLAY_KIB" ]; then
    die "FAIL: Projected writable overlay (${EST_OVERLAY_KIB} KiB) is below minimum (${MIN_OVERLAY_KIB} KiB)!"
fi

if [ "$EST_OVERLAY_KIB" -lt "$PREFERRED_OVERLAY_KIB" ]; then
    log_warn "Projected writable overlay (${EST_OVERLAY_KIB} KiB) is below preferred target (${PREFERRED_OVERLAY_KIB} KiB)."
else
    log_ok "Size & overlay headroom PASS (${EST_OVERLAY_KIB} KiB >= ${PREFERRED_OVERLAY_KIB} KiB preferred)."
fi

# 2. Verify OpenWrt fwtool metadata contains exact supported board_name
FWTOOL_BIN="${WORK_DIR}/imagebuilder/staging_dir/host/bin/fwtool"
if [ -x "$FWTOOL_BIN" ]; then
    META_JSON="$("$FWTOOL_BIN" -i - "$IMAGE_PATH")" || die "Could not extract firmware metadata."
    # OpenWrt selects new_supported_devices for compatibility versions above 1.0.
    if ! printf '%s' "$META_JSON" | jq -e --arg b "$DEVICE_BOARD_NAME" \
        '(if (.compat_version // "1.0") == "1.0" then .supported_devices else .new_supported_devices end) | index($b) != null' >/dev/null 2>&1; then
        die "FAIL: Firmware metadata does not declare supported board '${DEVICE_BOARD_NAME}'!"
    fi
    log_ok "fwtool metadata verified for board '${DEVICE_BOARD_NAME}'."
else
    die "fwtool binary not available; board metadata verification is required."
fi

# 3. Inspect embedded SquashFS filesystem (presence, executable bits, absence of secrets)
if command -v unsquashfs >/dev/null 2>&1; then
    SQFS_OFFSET="$(python3 - "$IMAGE_PATH" <<'PY'
import sys
data = open(sys.argv[1], 'rb').read()
pos = data.find(b'hsqs')
print(pos if pos >= 0 else -1)
PY
)"
    [ "$SQFS_OFFSET" -ge 0 ] || die "FAIL: SquashFS magic (hsqs) not found in firmware image!"

    SQFS_TMP="${WORK_DIR}/sqfs-inspect"
    assert_in_repo "$SQFS_TMP"
    rm -rf "$SQFS_TMP"
    mkdir -p "$SQFS_TMP"
    tail -c "+$((SQFS_OFFSET + 1))" "$IMAGE_PATH" > "${SQFS_TMP}/rootfs.sqfs"
    unsquashfs -ll "${SQFS_TMP}/rootfs.sqfs" > "${SQFS_TMP}/sqfs-list.txt"

    REQUIRED_FILES=(
        "etc/board.d/02_network"
        "usr/lib/lt72a-modem.sh"
        "usr/bin/modemband.sh"
        "usr/sbin/modemband-restore"
        "usr/sbin/modem-watchdog"
        "usr/sbin/modem-leds-monitor"
        "usr/sbin/wifi-led-monitor"
        "etc/init.d/modemband-restore"
        "etc/init.d/modem-watchdog"
        "etc/init.d/modem-leds"
        "etc/init.d/wifi-led"
        "etc/hotplug.d/tty/95-modemband-restore"
        "etc/uci-defaults/99-techdisk-defaults"
        "usr/share/modemband/17824055"
        "usr/share/3ginfo-lite/modem/usb/17824055"
        "usr/share/3ginfo-lite/3ginfo.sh"
        "etc/techdisk-release"
        "etc/banner"
        "etc/profile.d/techdisk-info.sh"
        "usr/share/luci/menu.d/luci-app-techdisk.json"
        "usr/share/rpcd/acl.d/luci-app-techdisk.json"
        "www/luci-static/resources/view/techdisk/about.js"
        "www/luci-static/resources/argon/branding.js"
        "www/luci-static/techdisk/favicon.svg"
        "www/luci-static/techdisk/ceylonwrt-logo.png"
        "www/luci-static/techdisk/ceylonwrt-logo-on-dark.png"
        "www/luci-static/techdisk/login-mobile.webp"
        "www/luci-static/techdisk/login-desktop.webp"
        "www/luci-static/techdisk/ceylonwrt-icon.png"
        "www/luci-static/techdisk/login-background.jpg"
        "www/luci-static/argon/img/argon.svg"
        "www/luci-static/argon/css/base.css"
        "www/luci-static/argon/css/admin.css"
        "www/luci-static/techdisk/ceylonwrt-icon-dark.svg"
        "usr/share/ucode/luci/template/themes/argon/head_meta.ut"
        "usr/share/ucode/luci/template/themes/argon/sysauth.ut"
        "usr/share/ucode/luci/template/themes/argon/login_form.ut"
        "usr/share/ucode/luci/template/themes/argon/header.ut"
        "usr/sbin/px5g"
        "lib/libustream-ssl.so"
    )
    for req in "${REQUIRED_FILES[@]}"; do
        if ! awk -v p="squashfs-root/${req}" '$NF == p { found=1 } END { exit !found }' "${SQFS_TMP}/sqfs-list.txt"; then
            die "FAIL: Required file missing from SquashFS: /${req}"
        fi
    done

    # Verify the board recipe actually shipped, before declaring the image usable.
    unsquashfs -cat "${SQFS_TMP}/rootfs.sqfs" etc/board.d/02_network > "${SQFS_TMP}/02_network"
    verify_sha256 "${SQFS_TMP}/02_network" fb94d98094e5e849cc1288e41c399ee900468e3691fc16af5853a9b699b46a53

    unsquashfs -cat "${SQFS_TMP}/rootfs.sqfs" lib/netifd/proto/ncm.sh > "${SQFS_TMP}/ncm.sh"
    verify_sha256 "${SQFS_TMP}/ncm.sh" 8ca894997b9224d646605dde2ffa5704e863f5138f26cb411293f38814296188

    unsquashfs -cat "${SQFS_TMP}/rootfs.sqfs" usr/bin/ttyd > "${SQFS_TMP}/ttyd"
    grep -aFq 'ttyd: TLS ALPN restricted to HTTP/1.1' "${SQFS_TMP}/ttyd" || die "Missing ttyd TLS patch"
    unsquashfs -cat "${SQFS_TMP}/rootfs.sqfs" etc/init.d/ttyd > "${SQFS_TMP}/ttyd.init"
    cmp "${REPO_ROOT}/files/etc/init.d/ttyd" "${SQFS_TMP}/ttyd.init" || die "Unexpected ttyd service policy"

    # Verify Phase 72 & 74A rights remediations survived packaging (Lucida-free librrd1, Lucide icons,
    # Public Domain MBPI + SL ITU-T E.212 mccmnc.dat, clean-room ISC cgi-io, libubox-MD5 mtd)
    unsquashfs -cat "${SQFS_TMP}/rootfs.sqfs" usr/lib/librrd.so.0.0.0 > "${SQFS_TMP}/librrd.so"
    ! grep -aFq 'gdLucida' "${SQFS_TMP}/librrd.so" || die "FAIL: Residual gdLucida symbol found in librrd.so.0.0.0!"
    unsquashfs -cat "${SQFS_TMP}/rootfs.sqfs" sbin/mtd > "${SQFS_TMP}/mtd"
    ! grep -aFq 'RSA Data Security' "${SQFS_TMP}/mtd" || die "FAIL: Residual RSA MD5 string found in /sbin/mtd!"
    grep -aFq 'md5_begin' "${SQFS_TMP}/mtd" || die "FAIL: /sbin/mtd does not reference libubox md5_begin!"
    unsquashfs -cat "${SQFS_TMP}/rootfs.sqfs" usr/libexec/cgi-io > "${SQFS_TMP}/cgi-io"
    [ -s "${SQFS_TMP}/cgi-io" ] || die "FAIL: /usr/libexec/cgi-io missing or empty!"
    unsquashfs -cat "${SQFS_TMP}/rootfs.sqfs" usr/share/3ginfo-lite/mccmnc.dat > "${SQFS_TMP}/mccmnc.dat"
    verify_sha256 "${SQFS_TMP}/mccmnc.dat" 48e7a908ca6a1698e4643ccbed15229ee27d5ab23668b3a344c3f3722bc55cdc
    unsquashfs -cat "${SQFS_TMP}/rootfs.sqfs" usr/share/3ginfo-lite/MCCMNC-LICENSE.txt > "${SQFS_TMP}/mccmnc.lic"
    verify_sha256 "${SQFS_TMP}/mccmnc.lic" 4d6d71a16af9c8100f88c653443ac795494a9a00690394dffb2773dfb4bf3622
    unsquashfs -cat "${SQFS_TMP}/rootfs.sqfs" www/luci-static/argon/icon/Lucide-LICENSE.txt > "${SQFS_TMP}/lucide.lic"
    verify_sha256 "${SQFS_TMP}/lucide.lic" b495047bd93a9b06913511076f504daba17d5bbeb3e0650f3bb53a4220329c57
    unsquashfs -cat "${SQFS_TMP}/rootfs.sqfs" www/luci-static/argon/icon/status.svg > "${SQFS_TMP}/status.svg"
    verify_sha256 "${SQFS_TMP}/status.svg" e466d71e95ed96f207d3397bb8dd8ea7607d83743b9f7cc76bdef492366f6495

    unsquashfs -cat "${SQFS_TMP}/rootfs.sqfs" etc/init.d/dropbear > "${SQFS_TMP}/login-check"
    verify_sha256 "${SQFS_TMP}/login-check" f3517ad5468fc103c158e0d0bb5e6e9beaedcad07b790da0c288827359d26410
    grep -Eq "^-.{2}x.* squashfs-root/etc/init.d/dropbear$" "${SQFS_TMP}/sqfs-list.txt" || die "Missing executable etc/init.d/dropbear"
    unsquashfs -cat "${SQFS_TMP}/rootfs.sqfs" etc/init.d/rpcd > "${SQFS_TMP}/login-check"
    verify_sha256 "${SQFS_TMP}/login-check" b7b9af71829c71a2c8fde974623d583d30d7ef2ee66ffd5ed0394e7d879acca8
    grep -Eq "^-.{2}x.* squashfs-root/etc/init.d/rpcd$" "${SQFS_TMP}/sqfs-list.txt" || die "Missing executable etc/init.d/rpcd"
    unsquashfs -cat "${SQFS_TMP}/rootfs.sqfs" etc/init.d/uhttpd > "${SQFS_TMP}/login-check"
    verify_sha256 "${SQFS_TMP}/login-check" ee2c965432eddc5f08a3e30fabd3890fff83565b44646ab15fed592a083b09a9
    grep -Eq "^-.{2}x.* squashfs-root/etc/init.d/uhttpd$" "${SQFS_TMP}/sqfs-list.txt" || die "Missing executable etc/init.d/uhttpd"
    unsquashfs -cat "${SQFS_TMP}/rootfs.sqfs" usr/libexec/login.sh > "${SQFS_TMP}/login-check"
    verify_sha256 "${SQFS_TMP}/login-check" 379227ee5b7d82d81a548695e15db35709de206ac2a61646fe4a803e3a0200d7
    grep -Eq "^-.{2}x.* squashfs-root/usr/libexec/login.sh$" "${SQFS_TMP}/sqfs-list.txt" || die "Missing executable usr/libexec/login.sh"
    unsquashfs -cat "${SQFS_TMP}/rootfs.sqfs" usr/lib/first-login.sh > "${SQFS_TMP}/login-check"
    verify_sha256 "${SQFS_TMP}/login-check" e57f391263f5802769e9bc59fde0dfd2db5a07ac136fb827e8bd2de0d1359a27
    unsquashfs -cat "${SQFS_TMP}/rootfs.sqfs" usr/share/first-login/cgi-bin/enroll > "${SQFS_TMP}/login-check"
    verify_sha256 "${SQFS_TMP}/login-check" 3903716400330d2e9a78d0f451f47e60b314b02351e22d0a4eb94718e92628fd
    grep -Eq "^-.{2}x.* squashfs-root/usr/share/first-login/cgi-bin/enroll$" "${SQFS_TMP}/sqfs-list.txt" || die "Missing executable usr/share/first-login/cgi-bin/enroll"
    unsquashfs -cat "${SQFS_TMP}/rootfs.sqfs" usr/share/first-login/index.html > "${SQFS_TMP}/login-check"
    verify_sha256 "${SQFS_TMP}/login-check" a00b8d191fb0cbae87db46ed0a9f06de40b3a31d95f24da743cd0e8b069bdc62
    unsquashfs -cat "${SQFS_TMP}/rootfs.sqfs" usr/share/first-login/setup.js > "${SQFS_TMP}/login-check"
    verify_sha256 "${SQFS_TMP}/login-check" b616386f40cf0d0a430779bfcd596ca679b031d845eed228eed7950346ed052b

    # Check the staged login customization and authentication fields survived packaging.
    LOGIN_TEMPLATE="$(unsquashfs -cat "${SQFS_TMP}/rootfs.sqfs" usr/share/ucode/luci/template/themes/argon/sysauth.ut)"
    LOGIN_FORM="$(unsquashfs -cat "${SQFS_TMP}/rootfs.sqfs" usr/share/ucode/luci/template/themes/argon/login_form.ut)"
    grep -Fq 'ceylonwrt-logo.png' <<< "$LOGIN_TEMPLATE" || die "FAIL: CeylonWRT login logo missing."
    grep -Fq 'name="luci_password"' <<< "$LOGIN_FORM" || die "FAIL: Login password field missing."
    ICON_HEAD="$(unsquashfs -cat "${SQFS_TMP}/rootfs.sqfs" usr/share/ucode/luci/template/themes/argon/head_meta.ut)"
    ICON_UI="$(unsquashfs -cat "${SQFS_TMP}/rootfs.sqfs" www/luci-static/resources/argon/branding.js)"
    grep -Fq 'href="/luci-static/techdisk/ceylonwrt-icon.png"' <<< "$ICON_HEAD" || die "FAIL: Default CeylonWRT favicon missing."
    grep -Fq 'href="/luci-static/techdisk/ceylonwrt-icon-dark.svg" media="(prefers-color-scheme: dark)"' <<< "$ICON_HEAD" || die "FAIL: Dark CeylonWRT favicon missing."
    grep -Fq "favicon: '/luci-static/techdisk/ceylonwrt-icon.png'" <<< "$ICON_UI" || die "FAIL: Default branding preview missing."
    unset ICON_HEAD ICON_UI
    unset LOGIN_TEMPLATE LOGIN_FORM
    # Verify executable permission bits inside SquashFS for all runtime scripts
    EXEC_FILES=(
        "usr/bin/modemband.sh"
        "usr/sbin/modemband-restore"
        "usr/sbin/modem-watchdog"
        "usr/sbin/modem-leds-monitor"
        "usr/sbin/wifi-led-monitor"
        "etc/init.d/modemband-restore"
        "etc/init.d/modem-watchdog"
        "etc/init.d/modem-leds"
        "etc/init.d/wifi-led"
        "etc/hotplug.d/tty/95-modemband-restore"
        "etc/uci-defaults/99-techdisk-defaults"
        "usr/share/modemband/17824055"
        "usr/share/3ginfo-lite/3ginfo.sh"
    )
    for ex in "${EXEC_FILES[@]}"; do
        mode_str="$(awk -v p="squashfs-root/${ex}" '$NF == p {print $1; exit}' "${SQFS_TMP}/sqfs-list.txt")"
        case "$mode_str" in
            -rwx*x*) ;;
            *) die "FAIL: Missing executable permission inside SquashFS for /${ex} (mode='${mode_str}')" ;;
        esac
    done

    # Verify forbidden sensitive files are absent from SquashFS
    FORBIDDEN_PATHS=(
        "etc/auth/.github_token"
        "etc/dropbear/dropbear_ed25519_host_key"
        "etc/dropbear/dropbear_rsa_host_key"
        "etc/dropbear/dropbear_ecdsa_host_key"
        "etc/dropbear/authorized_keys"
        "etc/uhttpd.key"
        "etc/uhttpd.crt"
        "etc/urandom.seed"
    )
    for forbid in "${FORBIDDEN_PATHS[@]}"; do
        if grep -Fq "squashfs-root/${forbid}" "${SQFS_TMP}/sqfs-list.txt"; then
            die "FAIL: Forbidden sensitive file found inside SquashFS: /${forbid}"
        fi
    done

    cp -f "${SQFS_TMP}/sqfs-list.txt" "${DIST_DIR}/squashfs-listing.txt"
    rm -rf "$SQFS_TMP"
    log_ok "SquashFS inspection PASS (all required scripts present with executable bits, zero forbidden files)."
else
    die "unsquashfs is required for firmware content verification."
fi
