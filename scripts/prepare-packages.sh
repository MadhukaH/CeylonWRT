#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# TechDisk WRT - Download, Verify & Stage Native APKv3 Packages for ImageBuilder
#
# OpenWrt 25.12.6 APKv3 Signing & Trust Model (verified in target/imagebuilder/files/Makefile):
# - Individual OpenWrt .apk archives built by `apk mkpkg` are unsigned ADB containers;
#   APKv3 cryptographically signs the repository index (`packages.adb`) which embeds
#   exact package digests.
# - Every third-party .apk is verified against its pinned SHA-256 digest in
#   config/third-party.lock, and every SDK-built .apk is verified against SHA256SUMS.
# - ImageBuilder runs with CONFIG_SIGNATURE_CHECK=y (never disabled) and signs the
#   local `packages/packages.adb` index with `keys/local-private-key.pem`, verified
#   by `apk add` against `keys/local-public-key.pem` and `keys/IceG-apkpub.pem`.

set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=lib/common.sh
source "${SCRIPT_DIR}/lib/common.sh"

DEVICE_ARG="${1:-}"
RELEASE_ARG="${2:-}"
SDK_PKG_DIR="${3:-${WORK_DIR:-${REPO_ROOT}/build}/sdk-packages}"

load_project_config "$DEVICE_ARG" "$RELEASE_ARG"

IB_DIR="${WORK_DIR}/imagebuilder"
IB_PKG_DIR="${IB_DIR}/packages"
IB_KEYS_DIR="${IB_DIR}/keys"
THIRDPARTY_DIR="${DL_DIR}/third-party-apk"

[ -d "$IB_DIR" ] || die "ImageBuilder not found at ${IB_DIR}. Run scripts/fetch-openwrt.sh imagebuilder first."
mkdir -p "$THIRDPARTY_DIR" "$IB_PKG_DIR" "$IB_KEYS_DIR"

# Verify ImageBuilder signature checking remains enabled
if [ -f "${IB_DIR}/.config" ] && ! grep -Fxq "CONFIG_SIGNATURE_CHECK=y" "${IB_DIR}/.config"; then
    die "Refusing build: CONFIG_SIGNATURE_CHECK=y is not enabled in ImageBuilder .config!"
fi
log_ok "Confirmed CONFIG_SIGNATURE_CHECK=y in OpenWrt ${OPENWRT_RELEASE} ImageBuilder."

# 1. Download & SHA-256 verify pinned native APK packages from upstream public releases
download_verified "$ARGON_THEME_URL"      "${THIRDPARTY_DIR}/${ARGON_THEME_APK}"      "$ARGON_THEME_SHA256"
download_verified "$ARGON_CONFIG_URL"     "${THIRDPARTY_DIR}/${ARGON_CONFIG_APK}"     "$ARGON_CONFIG_SHA256"
download_verified "$THREEGINFO_URL"       "${THIRDPARTY_DIR}/${THREEGINFO_APK}"       "$THREEGINFO_SHA256"
download_verified "$LUCI_MODEMBAND_URL"   "${THIRDPARTY_DIR}/${LUCI_MODEMBAND_APK}"   "$LUCI_MODEMBAND_SHA256"
download_verified "$ICEG_APK_PUBKEY_URL"  "${THIRDPARTY_DIR}/${ICEG_APK_PUBKEY_FILE}" "$ICEG_APK_PUBKEY_SHA256"

# 2. Verify all local packages are genuine APKv3 (ADBd magic), never blind IPK conversions
for apk_file in \
    "${THIRDPARTY_DIR}/${ARGON_THEME_APK}" \
    "${THIRDPARTY_DIR}/${ARGON_CONFIG_APK}" \
    "${THIRDPARTY_DIR}/${THREEGINFO_APK}" \
    "${THIRDPARTY_DIR}/${LUCI_MODEMBAND_APK}"; do
    magic="$(head -c 4 "$apk_file" | tr -d '\0')"
    if [ "$magic" != "ADBd" ]; then
        die "Package $(basename "$apk_file") is not a native OpenWrt APKv3 (ADBd) archive!"
    fi
    cp -f "$apk_file" "${IB_PKG_DIR}/"
done

# Install 4IceG public APK verification key into ImageBuilder trust store
cp -f "${THIRDPARTY_DIR}/${ICEG_APK_PUBKEY_FILE}" "${IB_KEYS_DIR}/"

# 3. Verify & copy SDK-built native APKs (techdisk-lte-band-manager, luci-app-atcommands, collectd)
[ -d "$SDK_PKG_DIR" ] || die "SDK packages directory missing: ${SDK_PKG_DIR}. Run scripts/build-sdk-packages.sh first."
[ -f "${SDK_PKG_DIR}/SHA256SUMS" ] || die "Missing SDK SHA256SUMS in ${SDK_PKG_DIR}."
(cd "$SDK_PKG_DIR" && sha256sum -c SHA256SUMS)
log_ok "Verified SDK-built APK checksums."

for sdk_apk in "${SDK_PKG_DIR}"/*.apk; do
    magic="$(head -c 4 "$sdk_apk" | tr -d '\0')"
    [ "$magic" = "ADBd" ] || die "SDK package $(basename "$sdk_apk") is not a valid APKv3 archive!"
    cp -f "$sdk_apk" "${IB_PKG_DIR}/"
done

# 4. Generate & sign ImageBuilder's local packages/packages.adb index cleanly
log_info "Generating signed local APK index (packages/packages.adb) via ImageBuilder ..."
make -C "$IB_DIR" _check_keys
if [ ! -s "${IB_KEYS_DIR}/local-private-key.pem" ] || [ ! -s "${IB_KEYS_DIR}/local-public-key.pem" ]; then
    die "ImageBuilder signing keys were not generated."
fi
make -C "$IB_DIR" package_index
[ -s "${IB_PKG_DIR}/packages.adb" ] || die "Failed to generate signed local packages/packages.adb!"

log_ok "All verified native APKv3 packages staged and indexed cleanly in ${IB_PKG_DIR}."
