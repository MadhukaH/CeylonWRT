#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# TechDisk WRT - Download and Cryptographically Verify Official OpenWrt ImageBuilder or SDK

set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=lib/common.sh
source "${SCRIPT_DIR}/lib/common.sh"

MODE="${1:-imagebuilder}"
DEVICE_ARG="${2:-}"
RELEASE_ARG="${3:-}"

load_project_config "$DEVICE_ARG" "$RELEASE_ARG"
mkdir -p "$DL_DIR" "$WORK_DIR"

command -v gpg >/dev/null 2>&1 || die "gpg is required for mandatory OpenWrt sha256sums.asc signature verification."

# 1. Verify pinned OpenWrt release public key file
GPG_KEY_PATH="${REPO_ROOT}/${OPENWRT_GPG_KEY_FILE}"
[ -f "$GPG_KEY_PATH" ] || die "Missing OpenWrt GPG public key: ${GPG_KEY_PATH}"
verify_sha256 "$GPG_KEY_PATH" "$OPENWRT_GPG_KEY_SHA256"

# 2. Download official sha256sums & detached OpenPGP signature
SUMS_FILE="${DL_DIR}/openwrt-${OPENWRT_RELEASE}-sha256sums"
SIG_FILE="${DL_DIR}/openwrt-${OPENWRT_RELEASE}-sha256sums.asc"

log_info "Fetching official OpenWrt ${OPENWRT_RELEASE} sha256sums and OpenPGP signature ..."
curl --fail --show-error --location --proto '=https' --tlsv1.2 --retry 3 \
    --output "$SUMS_FILE" "$TARGET_SHA256SUMS_URL"
curl --fail --show-error --location --proto '=https' --tlsv1.2 --retry 3 \
    --output "$SIG_FILE" "$TARGET_SHA256SUMS_ASC_URL"

# 3. Strictly verify OpenPGP signature in an isolated temporary GPG homedir
GPG_TMP="$(mktemp -d)"
trap 'rm -rf "$GPG_TMP"' EXIT
chmod 700 "$GPG_TMP"

gpg --homedir "$GPG_TMP" --batch --quiet --import "$GPG_KEY_PATH"

# Verify imported key fingerprint matches pinned OpenWrt Build System fingerprint
IMPORTED_FPRS="$(gpg --homedir "$GPG_TMP" --batch --with-colons --fingerprint | awk -F: '$1=="fpr"{print $10}')"
if ! printf '%s\n' "$IMPORTED_FPRS" | grep -Fxq "$OPENWRT_GPG_PRIMARY_FPR"; then
    die "Imported OpenWrt GPG primary fingerprint mismatch! Expected ${OPENWRT_GPG_PRIMARY_FPR}."
fi
if ! printf '%s\n' "$IMPORTED_FPRS" | grep -Fxq "$OPENWRT_GPG_SIGNING_SUBKEY_FPR"; then
    die "Imported OpenWrt GPG signing subkey mismatch! Expected ${OPENWRT_GPG_SIGNING_SUBKEY_FPR}."
fi

VERIFY_OUT="$(gpg --homedir "$GPG_TMP" --batch --status-fd 1 --verify "$SIG_FILE" "$SUMS_FILE" 2>&1)" \
    || die "OpenPGP verification FAILED for ${SIG_FILE}!"

if ! printf '%s\n' "$VERIFY_OUT" | grep -Fq "VALIDSIG ${OPENWRT_GPG_SIGNING_SUBKEY_FPR}"; then
    die "OpenPGP signature was NOT created by expected OpenWrt signing subkey ${OPENWRT_GPG_SIGNING_SUBKEY_FPR}!"
fi
log_ok "OpenPGP VALIDSIG verified against OpenWrt ${OPENWRT_RELEASE} Build System key (${OPENWRT_GPG_SIGNING_SUBKEY_FPR})."

# 4. Select requested artifact and cross-check pinned SHA-256 against signed sha256sums
if [ "$MODE" = "imagebuilder" ]; then
    ARCHIVE_NAME="$IMAGEBUILDER_ARCHIVE"
    ARCHIVE_URL="$IMAGEBUILDER_URL"
    ARCHIVE_SHA="$IMAGEBUILDER_SHA256"
    EXTRACT_DIR="${WORK_DIR}/imagebuilder"
elif [ "$MODE" = "sdk" ]; then
    ARCHIVE_NAME="$SDK_ARCHIVE"
    ARCHIVE_URL="$SDK_URL"
    ARCHIVE_SHA="$SDK_SHA256"
    EXTRACT_DIR="${WORK_DIR}/sdk"
else
    die "Unknown fetch mode '${MODE}'. Use 'imagebuilder' or 'sdk'."
fi

if ! grep -Fq "${ARCHIVE_SHA} *${ARCHIVE_NAME}" "$SUMS_FILE"; then
    die "Pinned SHA-256 for ${ARCHIVE_NAME} does not match GPG-verified OpenWrt sha256sums!"
fi
log_ok "Pinned SHA-256 matches GPG-verified OpenWrt ${OPENWRT_RELEASE} sha256sums."

ARCHIVE_PATH="${DL_DIR}/${ARCHIVE_NAME}"
download_verified "$ARCHIVE_URL" "$ARCHIVE_PATH" "$ARCHIVE_SHA"

assert_in_repo "$EXTRACT_DIR"
if [ ! -f "${EXTRACT_DIR}/.extracted_${ARCHIVE_SHA}" ]; then
    log_info "Extracting ${ARCHIVE_NAME} into ${EXTRACT_DIR} ..."
    rm -rf "$EXTRACT_DIR"
    mkdir -p "$EXTRACT_DIR"
    tar --zstd -xf "$ARCHIVE_PATH" --strip-components=1 -C "$EXTRACT_DIR"
    touch "${EXTRACT_DIR}/.extracted_${ARCHIVE_SHA}"
fi

log_ok "OpenWrt ${OPENWRT_RELEASE} ${MODE} verified and ready at ${EXTRACT_DIR}"
