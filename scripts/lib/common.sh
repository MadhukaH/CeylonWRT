#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# CeylonWRT - Shared Build Automation Helper Library

set -euo pipefail

# Resolve repository root safely
COMMON_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${COMMON_DIR}/../.." && pwd)"

log_info()  { printf '[INFO]  %s\n' "$*"; }
log_ok()    { printf '[OK]    %s\n' "$*"; }
log_warn()  { printf '[WARN]  %s\n' "$*" >&2; }
log_error() { printf '[ERROR] %s\n' "$*" >&2; }
die()       { log_error "$*"; exit 1; }

# Verify path stays strictly inside REPO_ROOT before destructive/clean ops
assert_in_repo() {
    local target="$1"
    local resolved
    resolved="$(realpath -m "$target")"
    case "$resolved" in
        "${REPO_ROOT}"/*) return 0 ;;
        *) die "Refusing operation outside repository root: ${target}" ;;
    esac
}

# Validate allowlisted value against space-separated list
assert_allowlisted() {
    local label="$1"
    local value="$2"
    local allowed="$3"
    local item
    for item in $allowed; do
        if [ "$item" = "$value" ]; then
            return 0
        fi
    done
    die "Invalid ${label} '${value}'. Approved values: ${allowed}"
}

# Validate semantic version format (e.g. 1.0.0 or 1.0.0-rc1)
assert_valid_version() {
    local ver="$1"
    # bash's own regex matcher anchors on the whole string, so an embedded newline cannot
    # sneak a second line past the check (grep would test each line separately).
    local pattern='^[0-9]+\.[0-9]+\.[0-9]+(-[a-zA-Z0-9.]+)?$'
    if ! [[ "$ver" =~ $pattern ]]; then
        die "Invalid firmware version '${ver}'. Expected semantic version (e.g. 1.0.0)."
    fi
}

# Load authoritative project, release, device, and lockfile configurations
load_project_config() {
    local req_device="${1:-}"
    local req_release="${2:-}"

    # shellcheck source=../../config/project.conf
    source "${REPO_ROOT}/config/project.conf"
    # shellcheck source=../../config/release.conf
    source "${REPO_ROOT}/config/release.conf"
    # shellcheck source=../../config/device.conf
    source "${REPO_ROOT}/config/device.conf"
    # shellcheck source=../../config/third-party.lock
    source "${REPO_ROOT}/config/third-party.lock"

    local selected_device="${req_device:-${DEFAULT_DEVICE_PROFILE}}"
    local selected_release="${req_release:-${OPENWRT_RELEASE}}"

    assert_allowlisted "device profile" "$selected_device" "$APPROVED_DEVICE_PROFILES"
    assert_allowlisted "OpenWrt release" "$selected_release" "$APPROVED_OPENWRT_RELEASES"

    local device_conf="${REPO_ROOT}/devices/${selected_device}/device.conf"
    [ -f "$device_conf" ] || die "Missing device configuration: ${device_conf}"
    # shellcheck source=../../devices/tozed_zlt-s12-pro/device.conf
    source "$device_conf"

    export REPO_ROOT
    export WORK_DIR="${REPO_ROOT}/build"
    export DIST_DIR="${REPO_ROOT}/dist"
    # OpenWrt reserves STAGING_DIR for its own SDK/ImageBuilder paths.
    unset STAGING_DIR STAGING_DIR_HOST STAGING_DIR_HOSTPKG
    export TECHDISK_STAGE_DIR="${REPO_ROOT}/staging"
    export DL_DIR="${WORK_DIR}/dl"
}

# Verify exact SHA-256 digest of a file
verify_sha256() {
    local file="$1"
    local expected="$2"
    [ -f "$file" ] || die "File not found for SHA-256 check: ${file}"
    local actual
    actual="$(sha256sum "$file" | awk '{print $1}')"
    if [ "${actual,,}" != "${expected,,}" ]; then
        die "SHA-256 mismatch for $(basename "$file"): expected=${expected} actual=${actual}"
    fi
    log_ok "Verified SHA-256: $(basename "$file")"
}

# Safe deterministic download with TLS enforcement and pinned SHA-256 check
download_verified() {
    local url="$1"
    local dest="$2"
    local expected_sha="$3"

    mkdir -p "$(dirname "$dest")"
    if [ -f "$dest" ]; then
        local current
        current="$(sha256sum "$dest" | awk '{print $1}')"
        if [ "${current,,}" = "${expected_sha,,}" ]; then
            log_ok "Using verified cached file: $(basename "$dest")"
            return 0
        fi
        log_warn "Cached file hash mismatch; re-downloading $(basename "$dest")"
        rm -f "$dest"
    fi

    log_info "Downloading $(basename "$dest") ..."
    curl --fail --show-error --location --proto '=https' --tlsv1.2 \
        --retry 3 --retry-delay 5 --connect-timeout 20 \
        --output "${dest}.part" "$url"
    mv "${dest}.part" "$dest"
    verify_sha256 "$dest" "$expected_sha"
}
