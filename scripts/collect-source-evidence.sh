#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Collect candidate upstream sources for an existing RC14 image for review.
set -euo pipefail
: "${REVIEW_ROOT:?Set REVIEW_ROOT to a new temporary directory}"
: "${ARTIFACT_DIR:?Set ARTIFACT_DIR to the verified firmware artifact directory}"
: "${PROJECT_ROOT:?Set PROJECT_ROOT to the control repository checkout}"
[[ ! -e "$REVIEW_ROOT" ]] || { echo 'Review directory already exists'; exit 1; }
mkdir -p "$REVIEW_ROOT"/{sources,project,sdk}
work="$REVIEW_ROOT"
ow="$work/openwrt"
jq -e '.openwrt_revision == "r33311-981c978eff" and .device_profile == "tozed_zlt-s12-pro"' "$ARTIFACT_DIR/build-info.json" >/dev/null
tar -xzf "$ARTIFACT_DIR/corresponding-source.tar.gz" -C "$work/project"
tar -xzf "$ARTIFACT_DIR/sdk-source.tar.gz" -C "$work/sdk"

checkout_commit() {
    local dir="$1" url="$2" commit="$3"
    git init -q "$dir"
    git -C "$dir" remote add origin "$url"
    git -C "$dir" fetch --depth 1 origin "$commit"
    git -C "$dir" checkout -q --detach FETCH_HEAD
    [[ "$(git -C "$dir" rev-parse HEAD)" == "$commit" ]]
}

# These snapshots are candidates for the package versions in RC14. The
# comparison below records mismatches instead of granting release clearance.
base=981c978eff636fc7d81f0ed17b00e2a6317c949a
luci=4574ce50db23612dffab7edd4ea2c3ac4bdc72c6
packages=1cd9b4ae718f0fbdd9797819e8668e009dfc9d3e
checkout_commit "$ow" https://github.com/openwrt/openwrt.git "$base"
mkdir -p "$ow/feeds"
checkout_commit "$ow/feeds/luci" https://github.com/openwrt/luci.git "$luci"
checkout_commit "$ow/feeds/packages" https://github.com/openwrt/packages.git "$packages"

git -C "$ow" archive --format=tar HEAD > "$work/sources/openwrt.tar"
git -C "$ow/feeds/luci" archive --format=tar HEAD > "$work/sources/luci.tar"
git -C "$ow/feeds/packages" archive --format=tar HEAD > "$work/sources/packages.tar"
printf 'openwrt %s\nluci %s\npackages %s\n' "$base" "$luci" "$packages" > "$work/sources/revisions.txt"
cat > "$ow/feeds.conf" <<EOF
src-git luci https://github.com/openwrt/luci.git^$luci
src-git packages https://github.com/openwrt/packages.git^$packages
EOF
(
    cd "$ow"
    ./scripts/feeds update -a -i
    ./scripts/feeds install -a
)

# Recreate the SDK recipes used for the image. The SDK source archive
# retains upstream snapshots; project patches are in the project archive.
cp -a "$work/sdk/3ginfo-lite/luci-app-3ginfo-lite" "$ow/package/"
cp -a "$work/sdk/modemband/luci-app-modemband" "$ow/package/"
cp -a "$work/sdk/atcommands" "$work/patched-atcommands"
at="$work/patched-atcommands/luci-app-atcommands"
sed -i 's/\r$//' "$at/root/usr/share/luci/menu.d/luci-app-atcommands.json" \
    "$at/root/usr/share/rpcd/acl.d/luci-app-atcommands.json"
patch --directory="$work/patched-atcommands" --strip=1 --fuzz=0 \
    < "$work/project/patches/luci-app-atcommands/001-fix-json-syntax-and-order.patch"
cp -a "$at" "$ow/package/"
mkdir -p "$ow/package/luci-theme-argon"
tar -C "$work/sdk/argon" --exclude='./compat' -cf - . | tar -C "$ow/package/luci-theme-argon" -xf -
cp -a "$work/sdk/argon/compat/luci-app-argon-config" "$ow/package/"
cp -a "$work/project/packages/techdisk-lte-band-manager" "$ow/package/"
mv "$ow/feeds/packages/utils/collectd" "$work/unused-collectd"
cp -a "$work/sdk/collectd-recipe/utils/collectd" "$ow/feeds/packages/utils/"

# Select image packages for source downloads. Toolchain, target and host
# source downloads are included by OpenWrt's download target.
cat > "$ow/.config" <<'EOF'
CONFIG_TARGET_ramips=y
CONFIG_TARGET_ramips_mt7621=y
CONFIG_TARGET_DEVICE_ramips_mt7621_DEVICE_tozed_zlt-s12-pro=y
EOF
while IFS= read -r name; do
    [[ "$name" =~ ^[A-Za-z0-9+_.-]+$ ]] || { echo 'Invalid package name'; exit 1; }
    printf 'CONFIG_PACKAGE_%s=y\n' "$name" >> "$ow/.config"
done < <(sed -n 's/^\([^ ]*\) - .*/\1/p' "$ARTIFACT_DIR/package-manifest.txt")
(
    cd "$ow"
    make defconfig
    node "$PROJECT_ROOT/scripts/check-source-inventory.cjs" "$ARTIFACT_DIR/package-manifest.txt" tmp/.packageinfo "$work/sources/recipe-comparison.json"
    make -j4 download
)

cp "$ow/.config" "$work/sources/build.config"
cp "$ow/tmp/.packageinfo" "$work/sources/packageinfo.txt"
cp "$ARTIFACT_DIR/build-info.json" "$ARTIFACT_DIR/package-manifest.txt" "$work/sources/"
cp "$ARTIFACT_DIR/sdk-source.tar.gz" "$ARTIFACT_DIR/corresponding-source.tar.gz" "$work/sources/"
mv "$ow/dl" "$work/sources/downloads"
cat > "$work/sources/REVIEW-STATUS.txt" <<'EOF'
Candidate source evidence only. Version matches do not prove binary provenance.
Review recipe-comparison.json, upstream notices, patches and source hashes.
Resolve all mismatches and missing recipes before approving distribution.
EOF
(cd "$work/sources" && find . -type f -print0 | sort -z | xargs -0 sha256sum > "$work/SOURCE-SHA256SUMS")
mv "$work/SOURCE-SHA256SUMS" "$work/sources/"
tar -C "$work" -czf "$work/source-review-candidate.tar.gz" sources
echo "Candidate source bundle: $work/source-review-candidate.tar.gz"
