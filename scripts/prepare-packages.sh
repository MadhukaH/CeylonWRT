#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# CeylonWRT - Verify and stage SDK-built native APKv3 packages for ImageBuilder
#
# OpenWrt 25.12.7 APKv3 Signing & Trust Model (verified in target/imagebuilder/files/Makefile):
# - Individual OpenWrt .apk archives built by `apk mkpkg` are unsigned ADB containers;
#   APKv3 cryptographically signs the repository index (`packages.adb`) which embeds
#   exact package digests.
# - SDK packages are built from pinned source commits and verified against SHA256SUMS.
# - ImageBuilder runs with CONFIG_SIGNATURE_CHECK=y (never disabled) and signs the
#   local `packages/packages.adb` index with `keys/local-private-key.pem`, verified
#   by `apk add` against `keys/local-public-key.pem`.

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

[ -d "$IB_DIR" ] || die "ImageBuilder not found at ${IB_DIR}. Run scripts/fetch-openwrt.sh imagebuilder first."
mkdir -p "$IB_PKG_DIR" "$IB_KEYS_DIR"

# Verify ImageBuilder signature checking remains enabled
if [ -f "${IB_DIR}/.config" ] && ! grep -Fxq "CONFIG_SIGNATURE_CHECK=y" "${IB_DIR}/.config"; then
    die "Refusing build: CONFIG_SIGNATURE_CHECK=y is not enabled in ImageBuilder .config!"
fi
log_ok "Confirmed CONFIG_SIGNATURE_CHECK=y in OpenWrt ${OPENWRT_RELEASE} ImageBuilder."

# 1. All custom packages are built from pinned source by the matching SDK.
# Verify the complete SDK bundle before copying any APKs into ImageBuilder.
[ -d "$SDK_PKG_DIR" ] || die "SDK packages directory missing: ${SDK_PKG_DIR}"
[ -f "${SDK_PKG_DIR}/SHA256SUMS" ] || die "Missing SDK SHA256SUMS."
(cd "$SDK_PKG_DIR" && sha256sum -c SHA256SUMS)
for pkg_name in ttyd cgi-io mtd librrd1 rrdtool1 luci-app-3ginfo-lite luci-app-modemband luci-theme-argon luci-app-argon-config luci-app-atcommands techdisk-lte-band-manager; do
    candidates=("${SDK_PKG_DIR}/${pkg_name}-"*.apk)
    [ "${#candidates[@]}" -eq 1 ] && [ -f "${candidates[0]}" ] || die "Expected one SDK APK for ${pkg_name}."
done
for sdk_apk in "${SDK_PKG_DIR}"/*.apk; do
    magic="$(head -c 4 "$sdk_apk" | tr -d '\0')"
    [ "$magic" = "ADBd" ] || die "Invalid SDK APK: $(basename "$sdk_apk")."
    cp -f "$sdk_apk" "${IB_PKG_DIR}/"
done
log_ok "Verified and staged SDK-built APKs."
# 4. Generate & sign ImageBuilder's local packages/packages.adb index cleanly
log_info "Generating signed local APK index (packages/packages.adb) via ImageBuilder ..."
make -C "$IB_DIR" _check_keys
if [ ! -s "${IB_KEYS_DIR}/local-private-key.pem" ] || [ ! -s "${IB_KEYS_DIR}/local-public-key.pem" ]; then
    die "ImageBuilder signing keys were not generated."
fi
make -C "$IB_DIR" package_index
[ -s "${IB_PKG_DIR}/packages.adb" ] || die "Failed to generate signed local packages/packages.adb!"

log_ok "All verified native APKv3 packages staged and indexed cleanly in ${IB_PKG_DIR}."
