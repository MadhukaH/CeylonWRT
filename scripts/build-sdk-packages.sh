#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# CeylonWRT - Build Native APK Packages via Matching OpenWrt 25.12.7 SDK
#
# Builds native APKv3 packages cleanly from verified public/original sources:
# 1. techdisk-lte-band-manager (clean-room GPL-2.0-only, PROVIDES:=modemband)
# 2. LuCI modem apps and Argon from pinned source commits
# 3. collectd + required 8 lightweight plugins (pinned openwrt/packages commit;
#    omits broken collectd-mod-mqtt which failed on upstream buildbot)

set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=lib/common.sh
source "${SCRIPT_DIR}/lib/common.sh"

DEVICE_ARG="${1:-}"
RELEASE_ARG="${2:-}"

load_project_config "$DEVICE_ARG" "$RELEASE_ARG"

SDK_DIR="${WORK_DIR}/sdk"
OUT_APK_DIR="${WORK_DIR}/sdk-packages"
SRC_DIR="${WORK_DIR}/sdk-sources"

[ -d "$SDK_DIR" ] || die "OpenWrt SDK not found at ${SDK_DIR}. Run scripts/fetch-openwrt.sh sdk first."

assert_in_repo "$OUT_APK_DIR"
assert_in_repo "$SRC_DIR"
rm -rf "$OUT_APK_DIR" "$SRC_DIR"
mkdir -p "$OUT_APK_DIR" "$SRC_DIR"
SDK_SOURCE_DIR="${WORK_DIR}/sdk-source"
assert_in_repo "$SDK_SOURCE_DIR"
rm -rf "$SDK_SOURCE_DIR"
mkdir -p "$SDK_SOURCE_DIR"

# Stage pinned snapshots and replace restricted webfonts before archiving. The
# project archive carries the patches applied during the build.
fetch_sdk_source() {
    local name="$1" url="$2" commit="$3" dir="${SRC_DIR}/$1"
    git init -q "$dir"
    git -C "$dir" remote add origin "$url"
    git -C "$dir" fetch --depth 1 origin "$commit"
    git -C "$dir" checkout -q FETCH_HEAD
    [ "$(git -C "$dir" rev-parse HEAD)" = "$commit" ] || die "Source commit mismatch: $name"
    mkdir -p "${SDK_SOURCE_DIR}/$name"
    git -C "$dir" archive HEAD | tar -x -C "${SDK_SOURCE_DIR}/$name"
}

fetch_sdk_source 3ginfo-lite "$THREEGINFO_SRC_REPO" "$THREEGINFO_SRC_COMMIT"
fetch_sdk_source modemband "$LUCI_MODEMBAND_SRC_REPO" "$LUCI_MODEMBAND_SRC_COMMIT"
fetch_sdk_source argon "$ARGON_SRC_REPO" "$ARGON_COMMIT"
python3 "${REPO_ROOT}/scripts/stage-argon-fonts.py" "$SDK_SOURCE_DIR/argon"
rm -rf "${SDK_DIR}/package/luci-app-3ginfo-lite" "${SDK_DIR}/package/luci-app-modemband" \
    "${SDK_DIR}/package/luci-theme-argon" "${SDK_DIR}/package/luci-app-argon-config"
cp -a "${SDK_SOURCE_DIR}/3ginfo-lite/luci-app-3ginfo-lite" "${SDK_DIR}/package/"
cp -a "${SDK_SOURCE_DIR}/modemband/luci-app-modemband" "${SDK_DIR}/package/"
cp -a "${SDK_SOURCE_DIR}/argon" "${SDK_DIR}/package/luci-theme-argon"
cp -a "${SDK_SOURCE_DIR}/argon/compat/luci-app-argon-config" "${SDK_DIR}/package/"
rm -rf "${SDK_DIR}/package/luci-theme-argon/compat"

# 1. Stage clean-room CeylonWRT LTE Band Manager package (GPL-2.0-only)
log_info "Staging clean-room techdisk-lte-band-manager package ..."
rm -rf "${SDK_DIR}/package/techdisk-lte-band-manager"
cp -a "${REPO_ROOT}/packages/techdisk-lte-band-manager" "${SDK_DIR}/package/techdisk-lte-band-manager"
chmod 0755 "${SDK_DIR}/package/techdisk-lte-band-manager/files/usr/bin/modemband.sh"

# 2. Prepare pinned luci-app-atcommands source + apply RFC 8259 JSON patch
log_info "Cloning pinned luci-app-atcommands (${ATCOMMANDS_SRC_COMMIT}) ..."
git init -q "${SRC_DIR}/luci-app-atcommands"
git -C "${SRC_DIR}/luci-app-atcommands" remote add origin "$ATCOMMANDS_SRC_REPO"
git -C "${SRC_DIR}/luci-app-atcommands" fetch --depth 1 origin "$ATCOMMANDS_SRC_COMMIT"
git -C "${SRC_DIR}/luci-app-atcommands" checkout -q FETCH_HEAD
mkdir -p "${SDK_SOURCE_DIR}/atcommands"
git -C "${SRC_DIR}/luci-app-atcommands" archive HEAD | tar -x -C "${SDK_SOURCE_DIR}/atcommands"

sed -i 's/\r$//' \
    "${SRC_DIR}/luci-app-atcommands/luci-app-atcommands/root/usr/share/luci/menu.d/luci-app-atcommands.json" \
    "${SRC_DIR}/luci-app-atcommands/luci-app-atcommands/root/usr/share/rpcd/acl.d/luci-app-atcommands.json"

patch --directory="${SRC_DIR}/luci-app-atcommands" --strip=1 --fuzz=0 \
    < "${REPO_ROOT}/patches/luci-app-atcommands/001-fix-json-syntax-and-order.patch"

jq empty "${SRC_DIR}/luci-app-atcommands/luci-app-atcommands/root/usr/share/luci/menu.d/luci-app-atcommands.json"
jq empty "${SRC_DIR}/luci-app-atcommands/luci-app-atcommands/root/usr/share/rpcd/acl.d/luci-app-atcommands.json"
log_ok "Patched and validated luci-app-atcommands source."

rm -rf "${SDK_DIR}/package/luci-app-atcommands"
cp -a "${SRC_DIR}/luci-app-atcommands/luci-app-atcommands" "${SDK_DIR}/package/luci-app-atcommands"

# Record the upstream notices in the SDK recipes before metadata generation.
for spec in 3ginfo-lite:GPL-3.0 atcommands:GPL-3.0 modemband:MIT; do
    recipe="${SDK_DIR}/package/luci-app-${spec%:*}/Makefile"
    grep -Eq '^include .*rules.mk' "$recipe" || die "Unexpected LuCI recipe: $recipe"
    if ! grep -Eq '^PKG_LICENSE[[:space:]]*[:?]?=' "$recipe"; then
        sed -i "/^include .*rules.mk/a PKG_LICENSE:=${spec#*:}" "$recipe"
    fi
    grep -Fxq "PKG_LICENSE:=${spec#*:}" "$recipe" || die "Review license change: $recipe"
done

# 3. Update SDK feeds (packages + luci) and pin collectd Makefile from verified commit
log_info "Updating OpenWrt SDK feeds ..."
(
    cd "$SDK_DIR"
    ./scripts/feeds update base packages luci
    ./scripts/feeds install ttyd rrdtool1 libltdl7 libiwinfo collectd
)

log_info "Pinning collectd recipe (${OPENWRT_PACKAGES_COMMIT}) ..."
git init -q "${SRC_DIR}/openwrt-packages"
git -C "${SRC_DIR}/openwrt-packages" remote add origin "$OPENWRT_PACKAGES_REPO"
git -C "${SRC_DIR}/openwrt-packages" fetch --depth 1 --filter=blob:none origin "$OPENWRT_PACKAGES_COMMIT"
git -C "${SRC_DIR}/openwrt-packages" sparse-checkout set utils/collectd
git -C "${SRC_DIR}/openwrt-packages" checkout -q FETCH_HEAD
mkdir -p "${SDK_SOURCE_DIR}/collectd-recipe"
git -C "${SRC_DIR}/openwrt-packages" archive HEAD utils/collectd | tar -x -C "${SDK_SOURCE_DIR}/collectd-recipe"

rm -rf "${SDK_DIR}/feeds/packages/utils/collectd"
cp -a "${SRC_DIR}/openwrt-packages/utils/collectd" "${SDK_DIR}/feeds/packages/utils/collectd"

# Use a separate pinned recipe and ship the applied patch with the SDK sources.
recipe="${SDK_DIR}/feeds/packages/utils/ttyd"
repo="${SRC_DIR}/openwrt-packages"
git -C "$repo" fetch --depth 1 --filter=blob:none origin "$TTYD_RECIPE_COMMIT"
[ "$(git -C "$repo" rev-parse FETCH_HEAD)" = "$TTYD_RECIPE_COMMIT" ] || die "Wrong ttyd recipe"
rm -rf "$recipe"
git -C "$repo" archive "$TTYD_RECIPE_COMMIT" utils/ttyd | tar -x -C "${SDK_DIR}/feeds/packages"
grep -Fxq "PKG_HASH:=$TTYD_SOURCE_SHA256" "$recipe/Makefile" || die "Wrong ttyd source"
grep -Fxq 'PKG_RELEASE:=1' "$recipe/Makefile" || die "Unexpected ttyd release"
sed -i 's/^PKG_RELEASE:=1$/PKG_RELEASE:=2/' "$recipe/Makefile"
mkdir -p "$recipe/patches"
cp "$REPO_ROOT/patches/ttyd/001-http1-websocket.patch" "$recipe/patches/"
cp -a "$recipe" "$SDK_SOURCE_DIR/ttyd-recipe"

# 4. Configure SDK cleanly: build ONLY required packages (explicitly omit collectd-mod-mqtt)
log_info "Configuring OpenWrt ${OPENWRT_RELEASE} SDK ..."
(
    cd "$SDK_DIR"
    cat > .config <<'EOF'
CONFIG_ALL_KMODS=n
CONFIG_ALL_NONSHARED=n
CONFIG_ALL=n
CONFIG_PACKAGE_techdisk-lte-band-manager=m
CONFIG_PACKAGE_luci-app-atcommands=m
CONFIG_PACKAGE_luci-app-3ginfo-lite=m
CONFIG_PACKAGE_luci-app-modemband=m
CONFIG_PACKAGE_luci-theme-argon=m
CONFIG_PACKAGE_luci-app-argon-config=m
CONFIG_PACKAGE_ttyd=m
CONFIG_PACKAGE_collectd=m
CONFIG_PACKAGE_collectd-mod-cpu=m
CONFIG_PACKAGE_collectd-mod-memory=m
CONFIG_PACKAGE_collectd-mod-interface=m
CONFIG_PACKAGE_collectd-mod-load=m
CONFIG_PACKAGE_collectd-mod-uptime=m
CONFIG_PACKAGE_collectd-mod-rrdtool=m
CONFIG_PACKAGE_collectd-mod-iwinfo=m
CONFIG_PACKAGE_collectd-mod-network=m
# Explicitly keep broken mqtt plugin disabled
# CONFIG_PACKAGE_collectd-mod-mqtt is not set
EOF
    make defconfig
    log_info "Building techdisk-lte-band-manager via SDK ..."
    make package/techdisk-lte-band-manager/compile -j"$(nproc)" V=s
    log_info "Building luci-app-atcommands via SDK ..."
    make package/luci-app-atcommands/compile -j"$(nproc)" V=s
    log_info "Building pinned modem and Argon LuCI packages via SDK ..."
    make package/luci-app-3ginfo-lite/compile -j"$(nproc)" V=s
    make package/luci-app-modemband/compile -j"$(nproc)" V=s
    make package/luci-theme-argon/compile -j"$(nproc)" V=s
    make package/luci-app-argon-config/compile -j"$(nproc)" V=s
    make package/feeds/packages/ttyd/compile -j"$(nproc)" V=s
    log_info "Building collectd and selected plugins via SDK ..."
    make package/feeds/packages/collectd/compile -j"$(nproc)" V=s
)

# 5. Collect built native APKv3 packages and verify ADBd header + SHA256SUMS
find "${SDK_DIR}/bin/packages/${ARCH_PACKAGES}" -type f \
    \( -name 'techdisk-lte-band-manager-*.apk' -o -name 'luci-app-atcommands-*.apk' \
       -o -name 'luci-app-3ginfo-lite-*.apk' -o -name 'luci-app-modemband-*.apk' \
       -o -name 'luci-theme-argon-*.apk' -o -name 'luci-app-argon-config-*.apk' -o -name 'ttyd-1.7.7-r2.apk' -o -name 'collectd-*.apk' \) \
    -exec cp -v {} "${OUT_APK_DIR}/" \;

APK_COUNT="$(find "$OUT_APK_DIR" -maxdepth 1 -name '*.apk' | wc -l)"
[ "$APK_COUNT" -ge 10 ] || die "Expected at least 10 SDK-built APK packages, found ${APK_COUNT}."

for f in "${OUT_APK_DIR}"/*.apk; do
    magic="$(head -c 4 "$f" | tr -d '\0')"
    [ "$magic" = "ADBd" ] || die "SDK output $(basename "$f") is not a valid APKv3 (ADBd) package!"
done

[ -s "$OUT_APK_DIR/ttyd-1.7.7-r2.apk" ] || die "Missing patched ttyd APK"
verify_sha256 "$SDK_DIR/dl/ttyd-1.7.7.tar.gz" "$TTYD_SOURCE_SHA256"
cp "$SDK_DIR/dl/ttyd-1.7.7.tar.gz" "$SDK_SOURCE_DIR/"
collectd_tar="${SDK_DIR}/dl/collectd-${COLLECTD_VERSION}.tar.bz2"
[ -f "$collectd_tar" ] || die "Collectd source archive missing from SDK download cache."
verify_sha256 "$collectd_tar" "$COLLECTD_SOURCE_SHA256"
cp "$collectd_tar" "${SDK_SOURCE_DIR}/"
for feed in base packages luci; do
    if [ -e "${SDK_DIR}/feeds/$feed/.git" ]; then
        revision="$(git -C "${SDK_DIR}/feeds/$feed" rev-parse HEAD)"
    else
        revision="unversioned-sdk-feed"
    fi
    printf '%s %s\n' "$feed" "$revision" >> "${SDK_SOURCE_DIR}/feed-revisions.txt"
done
tar -czf "${OUT_APK_DIR}/sdk-source.tar.gz" -C "$SDK_SOURCE_DIR" .
(
    cd "$OUT_APK_DIR"
    sha256sum *.apk sdk-source.tar.gz > SHA256SUMS
)

log_ok "SDK built ${APK_COUNT} native APKv3 packages into ${OUT_APK_DIR}"
