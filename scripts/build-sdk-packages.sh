#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# TechDisk WRT - Build Native APK Packages via Matching OpenWrt 25.12.6 SDK
#
# Builds native APKv3 packages cleanly from verified public/original sources:
# 1. techdisk-lte-band-manager (clean-room GPL-2.0-only, PROVIDES:=modemband)
# 2. luci-app-atcommands (patched from pinned 4IceG/luci-app-atcommands commit)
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

# 1. Stage clean-room TechDisk LTE Band Manager package (GPL-2.0-only)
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

# 3. Update SDK feeds (packages + luci) and pin collectd Makefile from verified commit
log_info "Updating OpenWrt SDK feeds ..."
(
    cd "$SDK_DIR"
    ./scripts/feeds update base packages luci
    ./scripts/feeds install rrdtool1 libltdl7 libiwinfo collectd
)

log_info "Pinning collectd recipe (${OPENWRT_PACKAGES_COMMIT}) ..."
git init -q "${SRC_DIR}/openwrt-packages"
git -C "${SRC_DIR}/openwrt-packages" remote add origin "$OPENWRT_PACKAGES_REPO"
git -C "${SRC_DIR}/openwrt-packages" fetch --depth 1 --filter=blob:none origin "$OPENWRT_PACKAGES_COMMIT"
git -C "${SRC_DIR}/openwrt-packages" sparse-checkout set utils/collectd
git -C "${SRC_DIR}/openwrt-packages" checkout -q FETCH_HEAD

rm -rf "${SDK_DIR}/feeds/packages/utils/collectd"
cp -a "${SRC_DIR}/openwrt-packages/utils/collectd" "${SDK_DIR}/feeds/packages/utils/collectd"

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
    log_info "Building collectd and selected plugins via SDK ..."
    make package/feeds/packages/collectd/compile -j"$(nproc)" V=s
)

# 5. Collect built native APKv3 packages and verify ADBd header + SHA256SUMS
find "${SDK_DIR}/bin/packages/${ARCH_PACKAGES}" -type f \
    \( -name 'techdisk-lte-band-manager-*.apk' -o -name 'luci-app-atcommands-*.apk' -o -name 'collectd-*.apk' \) \
    -exec cp -v {} "${OUT_APK_DIR}/" \;

APK_COUNT="$(find "$OUT_APK_DIR" -maxdepth 1 -name '*.apk' | wc -l)"
[ "$APK_COUNT" -ge 10 ] || die "Expected at least 10 SDK-built APK packages, found ${APK_COUNT}."

for f in "${OUT_APK_DIR}"/*.apk; do
    magic="$(head -c 4 "$f" | tr -d '\0')"
    [ "$magic" = "ADBd" ] || die "SDK output $(basename "$f") is not a valid APKv3 (ADBd) package!"
done

(
    cd "$OUT_APK_DIR"
    sha256sum *.apk > SHA256SUMS
)

log_ok "SDK built ${APK_COUNT} native APKv3 packages into ${OUT_APK_DIR}"
