#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# CeylonWRT - Generate Release Manifests, Checksums, Notes & Corresponding Source

set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=lib/common.sh
source "${SCRIPT_DIR}/lib/common.sh"

BUILD_VERSION="${1:-}"
DEVICE_ARG="${2:-}"
RELEASE_ARG="${3:-}"

load_project_config "$DEVICE_ARG" "$RELEASE_ARG"
BUILD_VERSION="${BUILD_VERSION:-${PROJECT_VERSION}}"
assert_valid_version "$BUILD_VERSION"

RELEASE_BIN_NAME="CeylonWRT-v${BUILD_VERSION}-${DEVICE_SHORT_TAG}-sysupgrade.bin"
RELEASE_BIN_PATH="${DIST_DIR}/${RELEASE_BIN_NAME}"
[ -f "$RELEASE_BIN_PATH" ] || die "Built firmware image missing: ${RELEASE_BIN_PATH}"

IMG_BYTES="$(stat -c '%s' "$RELEASE_BIN_PATH")"
IMG_KIB=$(( (IMG_BYTES + 1023) / 1024 ))
ALIGNED_KIB=$(( ((IMG_KIB + ERASE_BLOCK_KIB - 1) / ERASE_BLOCK_KIB) * ERASE_BLOCK_KIB ))
EST_OVERLAY_KIB=$(( FIRMWARE_PARTITION_KIB - ALIGNED_KIB ))
IMG_SHA256="$(sha256sum "$RELEASE_BIN_PATH" | awk '{print $1}')"
BUILD_TIMESTAMP="$(date -u '+%Y-%m-%dT%H:%M:%SZ')"
GIT_SHA="$(git -C "$REPO_ROOT" rev-parse HEAD 2>/dev/null || echo 'uncommitted')"

# 1. Generate corresponding-source.tar.gz for GPL-2.0-only / GPL-3.0 compliance
SRC_ARCHIVE="${DIST_DIR}/corresponding-source.tar.gz"
log_info "Creating corresponding source archive (${SRC_ARCHIVE}) ..."
SDK_SOURCE_ARCHIVE="${WORK_DIR}/sdk-packages/sdk-source.tar.gz"
[ -f "$SDK_SOURCE_ARCHIVE" ] || die "SDK source archive missing."
cp "$SDK_SOURCE_ARCHIVE" "${DIST_DIR}/sdk-source.tar.gz"
tar --create --gzip --file "$SRC_ARCHIVE" \
    --directory "$REPO_ROOT" \
    --exclude='.git' \
    --exclude='build' \
    --exclude='dist' \
    --exclude='staging' \
    .github .gitattributes .gitignore config devices files packages patches scripts tests branding docs licenses manifests \
    LICENSE NOTICE THIRD_PARTY_LICENSES.md SOURCE_AVAILABILITY.md VERSION README.md BUILDING.md

# 2. Generate build-info.json
jq -n \
    --arg project "$PROJECT_NAME" \
    --arg edition "$PROJECT_EDITION" \
    --arg version "$BUILD_VERSION" \
    --arg openwrt_release "$OPENWRT_RELEASE" \
    --arg openwrt_revision "$OPENWRT_REVISION" \
    --arg kernel "$OPENWRT_KERNEL" \
    --arg device_profile "$DEVICE_PROFILE" \
    --arg board_name "$DEVICE_BOARD_NAME" \
    --arg arch "$ARCH_PACKAGES" \
    --arg filename "$RELEASE_BIN_NAME" \
    --arg sha256 "$IMG_SHA256" \
    --arg git_commit "$GIT_SHA" \
    --arg built_at_utc "$BUILD_TIMESTAMP" \
    --argjson image_bytes "$IMG_BYTES" \
    --argjson image_kib "$IMG_KIB" \
    --argjson partition_kib "$FIRMWARE_PARTITION_KIB" \
    --argjson projected_overlay_kib "$EST_OVERLAY_KIB" \
    '{
        project: $project,
        edition: $edition,
        version: $version,
        openwrt_release: $openwrt_release,
        openwrt_revision: $openwrt_revision,
        kernel: $kernel,
        device_profile: $device_profile,
        board_name: $board_name,
        architecture: $arch,
        sysupgrade_file: $filename,
        sysupgrade_sha256: $sha256,
        image_bytes: $image_bytes,
        image_kib: $image_kib,
        partition_kib: $partition_kib,
        projected_overlay_kib: $projected_overlay_kib,
        git_commit: $git_commit,
        built_at_utc: $built_at_utc
    }' > "${DIST_DIR}/build-info.json"

# 3. Generate release-notes.md
cat > "${DIST_DIR}/release-notes.md" <<EOF
# ${PROJECT_NAME} v${BUILD_VERSION} — ${PROJECT_EDITION}

- **Target Device:** ${DEVICE_VENDOR} ${DEVICE_MODEL} (\`${DEVICE_BOARD_NAME}\`)
- **OpenWrt Base:** OpenWrt ${OPENWRT_RELEASE} (\`${OPENWRT_REVISION}\`, Linux \`${OPENWRT_KERNEL}\`, \`${OPENWRT_PKG_FORMAT}\`)
- **Sysupgrade Image:** \`${RELEASE_BIN_NAME}\`
- **Image Size:** ${IMG_KIB} KiB (${IMG_BYTES} bytes) / ${FIRMWARE_PARTITION_KIB} KiB partition limit
- **Projected Writable Overlay:** ${EST_OVERLAY_KIB} KiB
- **Build Commit:** \`${GIT_SHA}\`
- **Build Timestamp (UTC):** ${BUILD_TIMESTAMP}

## Important First-Boot Security Notice
- Connect via trusted Ethernet to \`https://192.168.2.1\` on first boot. The device generates a self-signed certificate.
- Set a strong administrator password immediately.
- Both \`CeylonWRT_2.4G\` and \`CeylonWRT_5G\` APs start enabled with a device-local random WPA2-PSK AES/CCMP passphrase. View or change it under **Network → Wireless**.
- Verify \`SHA256SUMS\` and run \`sysupgrade -T\` before flashing. Never force-flash.

## Source & Licensing
Corresponding source scripts, patches, pinned package lockfile, and license notices are included in \`corresponding-source.tar.gz\`. See \`THIRD_PARTY_LICENSES.md\` and \`SOURCE_AVAILABILITY.md\`.
EOF

# 4. Generate SHA256SUMS for all release assets
(
    cd "$DIST_DIR"
    rm -f SHA256SUMS
    assets=("$RELEASE_BIN_NAME" build-info.json release-notes.md corresponding-source.tar.gz sdk-source.tar.gz)
    [ ! -f package-manifest.txt ] || assets+=(package-manifest.txt)
    [ ! -f squashfs-listing.txt ] || assets+=(squashfs-listing.txt)
    sha256sum "${assets[@]}" > SHA256SUMS
)

log_ok "Release manifests and SHA256SUMS generated in ${DIST_DIR}"
