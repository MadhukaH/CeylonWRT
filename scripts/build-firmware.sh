#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# CeylonWRT - Deterministic Firmware Image Build Orchestrator (ImageBuilder)

set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=lib/common.sh
source "${SCRIPT_DIR}/lib/common.sh"

DEVICE_ARG="${1:-}"
RELEASE_ARG="${2:-}"
VERSION_ARG="${3:-}"

load_project_config "$DEVICE_ARG" "$RELEASE_ARG"
BUILD_VERSION="${VERSION_ARG:-${PROJECT_VERSION}}"
assert_valid_version "$BUILD_VERSION"
export TECHDISK_BUILD_VERSION="$BUILD_VERSION"

IB_DIR="${WORK_DIR}/imagebuilder"
STAGED_FILES="${TECHDISK_STAGE_DIR}/files"

[ -d "$IB_DIR" ] || die "ImageBuilder missing at ${IB_DIR}. Run scripts/fetch-openwrt.sh imagebuilder first."
[ -d "$STAGED_FILES" ] || die "Staged files missing at ${STAGED_FILES}. Run scripts/apply-patches.sh first."

# Parse declarative package manifest (strip comments & blank lines, check duplicates)
PKG_FILE="${REPO_ROOT}/config/packages.txt"
[ -f "$PKG_FILE" ] || die "Package manifest missing: ${PKG_FILE}"

PACKAGES_LIST="$(grep -Ev '^[[:space:]]*(#|$)' "$PKG_FILE" | tr '\n' ' ' | sed 's/[[:space:]]*$//')"
[ -n "$PACKAGES_LIST" ] || die "Resolved package list is empty."

log_info "Building ${PROJECT_NAME} v${BUILD_VERSION} (${PROJECT_EDITION})"
log_info "OpenWrt Base: ${OPENWRT_RELEASE} | Device: ${DEVICE_PROFILE} | Arch: ${ARCH_PACKAGES}"

assert_in_repo "$DIST_DIR"
rm -rf "$DIST_DIR"
mkdir -p "$DIST_DIR"

python3 "${SCRIPT_DIR}/bind-sdk-versions.py" "${IB_DIR}/Makefile" "${WORK_DIR}/sdk-packages" "$PACKAGES_LIST"

# Invoke official OpenWrt ImageBuilder
(
    cd "$IB_DIR"
    make image \
        PROFILE="${DEVICE_PROFILE}" \
        PACKAGES="${PACKAGES_LIST}" \
        FILES="${STAGED_FILES}" \
        EXTRA_IMAGE_NAME="ceylonwrt-v${BUILD_VERSION}"
)

# Locate generated sysupgrade image
BUILT_BIN="$(find "${IB_DIR}/bin/targets/${TARGET_NAME}/${SUBTARGET_NAME}" \
    -maxdepth 1 -type f -name "*${OUTPUT_SYSUPGRADE_SUFFIX}" | head -n 1)"
[ -f "$BUILT_BIN" ] || die "Expected sysupgrade image matching *${OUTPUT_SYSUPGRADE_SUFFIX} not found!"

BUILT_MANIFEST="$(find "${IB_DIR}/bin/targets/${TARGET_NAME}/${SUBTARGET_NAME}" \
    -maxdepth 1 -type f -name '*.manifest' | head -n 1 || true)"

RELEASE_BIN_NAME="CeylonWRT-v${BUILD_VERSION}-${DEVICE_SHORT_TAG}-sysupgrade.bin"
cp -f "$BUILT_BIN" "${DIST_DIR}/${RELEASE_BIN_NAME}"
if [ -n "$BUILT_MANIFEST" ] && [ -f "$BUILT_MANIFEST" ]; then
    cp -f "$BUILT_MANIFEST" "${DIST_DIR}/package-manifest.txt"
else
    (cd "$IB_DIR" && make -s manifest PROFILE="$DEVICE_PROFILE" PACKAGES="$PACKAGES_LIST") > "${DIST_DIR}/package-manifest.txt"
    [ -s "${DIST_DIR}/package-manifest.txt" ] || die "Package manifest generation failed."
fi

log_ok "Firmware image created: ${DIST_DIR}/${RELEASE_BIN_NAME}"

# Run automated firmware validation and release metadata generation (bash-invoked for Windows checkout safety)
bash "${SCRIPT_DIR}/validate-firmware.sh" "${DIST_DIR}/${RELEASE_BIN_NAME}" "$DEVICE_PROFILE" "$OPENWRT_RELEASE"
bash "${SCRIPT_DIR}/generate-manifest.sh" "$BUILD_VERSION" "$DEVICE_PROFILE" "$OPENWRT_RELEASE"
