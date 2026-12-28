#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# CeylonWRT - Stage Custom Files and Apply Verified Upstream Patches Safely
#
# Copies runtime files, enforces permissions, extracts SHA-256-pinned APK
# members, applies patches and branding, and fails on unexpected upstream files.

set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=lib/common.sh
source "${SCRIPT_DIR}/lib/common.sh"

DEVICE_ARG="${1:-}"
RELEASE_ARG="${2:-}"

load_project_config "$DEVICE_ARG" "$RELEASE_ARG"

IB_DIR="${WORK_DIR}/imagebuilder"
OUT_FILES="${TECHDISK_STAGE_DIR}/files"
EXTRACT_TMP="${WORK_DIR}/patch-extract"

[ -f "${IB_DIR}/packages/packages.adb" ] || die "Signed packages.adb missing. Run scripts/prepare-packages.sh first."

assert_in_repo "$OUT_FILES"
assert_in_repo "$EXTRACT_TMP"
rm -rf "$OUT_FILES" "$EXTRACT_TMP"
mkdir -p "$OUT_FILES" "$EXTRACT_TMP"

# 1. Copy CeylonWRT custom runtime scripts & defaults
cp -a "${REPO_ROOT}/files/." "${OUT_FILES}/"

bash "${SCRIPT_DIR}/stage-board.sh" "${EXTRACT_TMP}/02_network.orig" "$OUT_FILES"

python3 "$SCRIPT_DIR/stage-first-login.py" "$OUT_FILES"

# Use the exact protocol script shipped by the approved OpenWrt base.
ncm="$OUT_FILES/lib/netifd/proto/ncm.sh"
mkdir -p "$(dirname "$ncm")"
download_verified \
    'https://raw.githubusercontent.com/openwrt/openwrt/be3d18fc70e57c6bda02945756935599bf4bb56b/package/network/utils/comgt/files/ncm.sh' \
    "$EXTRACT_TMP/ncm.orig" 05ac2d246ab6aa1b56e426ad0f17d1267d31c2ae5c952a952ac0b7e967429493
cp "$EXTRACT_TMP/ncm.orig" "$ncm"
patch --directory="$OUT_FILES" --strip=1 --fuzz=0 < "$REPO_ROOT/patches/comgt-ncm/001-filter-registration.patch"
chmod 0755 "$ncm"
bash "$REPO_ROOT/tests/ncm-response-test.sh" "$ncm"

# Enforce LF line endings on all staged text files
find "$OUT_FILES" -type f -exec grep -Iq . {} \; -print0 | while IFS= read -r -d '' f; do
    if grep -q $'\r' "$f"; then
        die "CRLF line endings detected in staged file: ${f}"
    fi
done

# Enforce exact POSIX permissions (defense against Windows 100644 checkout mode)
chmod 0644 "${OUT_FILES}/usr/lib/lt72a-modem.sh"
chmod 0644 "${OUT_FILES}/usr/share/3ginfo-lite/modem/usb/17824055"
while IFS= read -r rel; do
    case "$rel" in
        files/*)
            target="${OUT_FILES}/${rel#files/}"
            [ -f "$target" ] || die "Expected executable file missing from staging: ${rel}"
            chmod 0755 "$target"
            ;;
    esac
done < <(grep -Ev '^[[:space:]]*(#|$)' "${REPO_ROOT}/config/executable-files.txt")

# Extract SDK-built APKs verified by prepare-packages.sh.
extract_pkg_member() {
    local pkg_name="$1"
    local member_rel="$2"
    local dest_root="$3"
    local apk_bin="${IB_DIR}/staging_dir/host/bin/apk"

    [ -x "$apk_bin" ] || die "ImageBuilder host apk binary not found at ${apk_bin}."

    local pkg_root="${EXTRACT_TMP}/${pkg_name}"
    if [ ! -d "$pkg_root" ]; then
        mkdir -p "$pkg_root"
        case "$pkg_name" in
            luci-app-3ginfo-lite|luci-app-modemband|luci-theme-argon) ;;
            *) die "Package is not approved for extraction: $pkg_name" ;;
        esac
        local candidates=("${IB_DIR}/packages/${pkg_name}-"*.apk)
        [ "${#candidates[@]}" -eq 1 ] && [ -f "${candidates[0]}" ] || die "Expected one SDK APK for $pkg_name."
        "$apk_bin" extract --allow-untrusted --no-chown --destination "$pkg_root" "${candidates[0]}"
    fi

    local src="${pkg_root}/${member_rel}"
    [ -f "$src" ] || die "Expected member '${member_rel}' missing inside verified package '${pkg_name}'."
    mkdir -p "${dest_root}/$(dirname "$member_rel")"
    cp -f "$src" "${dest_root}/${member_rel}"
}

# 2. Patch 3ginfo.sh from verified luci-app-3ginfo-lite APK (fail-safe zero-fuzz)
log_info "Extracting and patching usr/share/3ginfo-lite/3ginfo.sh ..."
extract_pkg_member "luci-app-3ginfo-lite" "usr/share/3ginfo-lite/3ginfo.sh" "$OUT_FILES"
verify_sha256 "${OUT_FILES}/usr/share/3ginfo-lite/3ginfo.sh" \
    "def07bcd95ba5b0bc70f5bab2135c4438554865f19c6bef3a1187d17cfcd55ec"
patch --directory="$OUT_FILES" --strip=1 --fuzz=0 \
    < "${REPO_ROOT}/patches/luci-app-3ginfo-lite/001-flock-sms-tool.patch"
verify_sha256 "${OUT_FILES}/usr/share/3ginfo-lite/3ginfo.sh" \
    "198d04ad5ec45ade4788e107d1659ffb2ec02695ceca736ffe0c427447988863"
patch --directory="$OUT_FILES" --strip=1 --fuzz=0 < "${REPO_ROOT}/patches/luci-app-3ginfo-lite/003-resolve-at-link.patch"
verify_sha256 "${OUT_FILES}/usr/share/3ginfo-lite/3ginfo.sh" "85879143d86468acdf6733acfb9659e1e89158f2206310a2d385567a2ea82ade"
chmod 0755 "${OUT_FILES}/usr/share/3ginfo-lite/3ginfo.sh"
sh -n "${OUT_FILES}/usr/share/3ginfo-lite/3ginfo.sh"

# Harden 3gdetail.js optional modemdefine loading cleanly
log_info "Extracting and hardening www/luci-static/resources/view/modem/3gdetail.js ..."
extract_pkg_member "luci-app-3ginfo-lite" "www/luci-static/resources/view/modem/3gdetail.js" "$OUT_FILES"
python3 - "${OUT_FILES}/www/luci-static/resources/view/modem/3gdetail.js" <<'PY'
import sys, pathlib
p = pathlib.Path(sys.argv[1])
s = p.read_text(encoding='utf-8')
target = "uci.load('modemdefine')"
replacement = "L.resolveDefault(uci.load('modemdefine'),null)"
if target not in s:
    sys.exit("Unexpected upstream change: uci.load('modemdefine') not found in 3gdetail.js")
if replacement not in s:
    s = s.replace(target, replacement)
    p.write_text(s, encoding='utf-8', newline='\n')
PY
chmod 0644 "${OUT_FILES}/www/luci-static/resources/view/modem/3gdetail.js"
log_ok "Patched 3ginfo.sh and hardened 3gdetail.js."

# 3. Patch luci-app-modemband.json (LTE-only clean menu, fail-safe zero-fuzz)
log_info "Extracting and patching usr/share/luci/menu.d/luci-app-modemband.json ..."
extract_pkg_member "luci-app-modemband" "usr/share/luci/menu.d/luci-app-modemband.json" "$OUT_FILES"
sed -i 's/\r$//' "${OUT_FILES}/usr/share/luci/menu.d/luci-app-modemband.json"
patch --directory="$OUT_FILES" --strip=1 --fuzz=0 \
    < "${REPO_ROOT}/patches/luci-app-modemband/001-lte-only-menu.patch"
jq empty "${OUT_FILES}/usr/share/luci/menu.d/luci-app-modemband.json"
chmod 0644 "${OUT_FILES}/usr/share/luci/menu.d/luci-app-modemband.json"
log_ok "Patched and validated luci-app-modemband.json."

# Preserve the pinned Argon templates and stylesheet, then add local branding.
log_info "Applying CeylonWRT branding to the pinned Argon theme ..."
extract_pkg_member "luci-theme-argon" "www/luci-static/argon/css/base.css" "$OUT_FILES"
extract_pkg_member "luci-theme-argon" "www/luci-static/argon/css/admin.css" "$OUT_FILES"
extract_pkg_member "luci-theme-argon" "usr/share/ucode/luci/template/themes/argon/head_meta.ut" "$OUT_FILES"
extract_pkg_member "luci-theme-argon" "www/luci-static/resources/argon/branding.js" "$OUT_FILES"

# Apply CeylonWRT to the actual Argon login and navigation templates.
extract_pkg_member "luci-theme-argon" "usr/share/ucode/luci/template/themes/argon/sysauth.ut" "$OUT_FILES"
extract_pkg_member "luci-theme-argon" "usr/share/ucode/luci/template/themes/argon/header.ut" "$OUT_FILES"
python3 "${REPO_ROOT}/branding/customize-login.py" "$OUT_FILES"
python3 - "$OUT_FILES" <<'PY'
import pathlib, re, sys
root = pathlib.Path(sys.argv[1]) / 'usr/share/ucode/luci/template/themes/argon'
header = root / 'header.ut'
text = header.read_text(encoding='utf-8')
pattern = r'(<a class="brand"[^>]*>){{ hostname }}</a>'
text, count = re.subn(pattern, r'\1CeylonWRT</a>', text)
if count != 2:
    sys.exit('Unexpected Argon navigation template')
# Keep the upstream password warning and guide first sign-in to the native
# password form. The guard is UI guidance only, never an authorization check.
guard = "{% if (getuid() == 0 && getspnam('root')?.pwdp === ''): %}"
if text.count(guard) != 1:
    sys.exit("Unexpected Argon first-login template")
text = text.replace(guard, guard + """
{% if (ctx.authsession && dispatcher.lookup("admin/system/admin/password")): %}
<script>
(function () {
    var passwordPage = '{{ dispatcher.build_url("admin/system/admin/password") }}';
    if (location.pathname.replace(/\\/$/, '') !== passwordPage)
        location.replace(passwordPage);
})();
</script>
{% endif %}
""")
header.write_text(text, encoding='utf-8', newline='\n')
PY

cat "${REPO_ROOT}/branding/techdisk.css" >> "${OUT_FILES}/www/luci-static/argon/css/base.css"
cat "${REPO_ROOT}/branding/techdisk-admin.css" >> "${OUT_FILES}/www/luci-static/argon/css/admin.css"
head_meta="${OUT_FILES}/usr/share/ucode/luci/template/themes/argon/head_meta.ut"
grep -Fq ' - LuCI</title>' "$head_meta" || die "Unexpected Argon title template."
sed -i 's/ - LuCI<\/title>/ - CeylonWRT<\/title>/' "$head_meta"
python3 "${REPO_ROOT}/branding/customize-icons.py" "$OUT_FILES"
chmod 0644 "${OUT_FILES}/www/luci-static/argon/css/base.css" "${OUT_FILES}/www/luci-static/argon/css/admin.css" "$head_meta"

# 4. Write build metadata marker inside /etc/techdisk-release (preserves genuine /etc/openwrt_release)
mkdir -p "${OUT_FILES}/etc"
cat > "${OUT_FILES}/etc/techdisk-release" <<EOF
TECHDISK_NAME="${PROJECT_NAME}"
TECHDISK_EDITION="${PROJECT_EDITION}"
TECHDISK_VERSION="${TECHDISK_BUILD_VERSION:-${PROJECT_VERSION}}"
TECHDISK_OPENWRT_BASE="${OPENWRT_RELEASE}"
TECHDISK_DEVICE="${DEVICE_PROFILE}"
TECHDISK_REPO="${PROJECT_REPO_URL}"
EOF
chmod 0644 "${OUT_FILES}/etc/techdisk-release"

log_ok "Custom files and verified upstream patches staged at ${OUT_FILES}."
