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

# Extract only exact, SHA-256-pinned third-party APKs. The final image still uses
# ImageBuilder's signed index. Extraction avoids installing package dependencies.
extract_pkg_member() {
    local pkg_name="$1"
    local member_rel="$2"
    local dest_root="$3"
    local apk_bin="${IB_DIR}/staging_dir/host/bin/apk"

    [ -x "$apk_bin" ] || die "ImageBuilder host apk binary not found at ${apk_bin}."

    local pkg_root="${EXTRACT_TMP}/${pkg_name}"
    if [ ! -d "$pkg_root" ]; then
        mkdir -p "$pkg_root"
        local apk_file apk_sha
        case "$pkg_name" in
            luci-app-3ginfo-lite) apk_file="$THREEGINFO_APK"; apk_sha="$THREEGINFO_SHA256" ;;
            luci-app-modemband) apk_file="$LUCI_MODEMBAND_APK"; apk_sha="$LUCI_MODEMBAND_SHA256" ;;
            luci-theme-argon) apk_file="$ARGON_THEME_APK"; apk_sha="$ARGON_THEME_SHA256" ;;
            *) die "Package is not approved for extraction: ${pkg_name}" ;;
        esac
        verify_sha256 "${IB_DIR}/packages/${apk_file}" "$apk_sha"
        "$apk_bin" extract --allow-untrusted --no-chown --destination "$pkg_root" \
            "${IB_DIR}/packages/${apk_file}"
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
    "73d61f5201ff54063b8fde50f5ca651e18b9b7c9256de82a53fd6f52a3f46bf4"
patch --directory="$OUT_FILES" --strip=1 --fuzz=0 \
    < "${REPO_ROOT}/patches/luci-app-3ginfo-lite/001-flock-sms-tool.patch"
verify_sha256 "${OUT_FILES}/usr/share/3ginfo-lite/3ginfo.sh" \
    "219789770b0aa3f129b94b2a9d747f74f8d55b74c43e78952a0d9da8f336f66e"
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

# Apply CeylonWRT to the actual Argon login and navigation templates.
extract_pkg_member "luci-theme-argon" "usr/share/ucode/luci/template/themes/argon/sysauth.ut" "$OUT_FILES"
extract_pkg_member "luci-theme-argon" "usr/share/ucode/luci/template/themes/argon/header.ut" "$OUT_FILES"
python3 - "$OUT_FILES" <<'PY'
import pathlib, re, sys
root = pathlib.Path(sys.argv[1]) / 'usr/share/ucode/luci/template/themes/argon'
login = root / 'sysauth.ut'
text = login.read_text(encoding='utf-8')
text, count = re.subn(r'(?:let|const) logo_url = [^;]+;', 'const logo_url = "/luci-static/techdisk/ceylonwrt-logo.png";', text)
if count != 1 or "{% include('themes/' + theme + '/login_background', { cfg: cfg }) %}" not in text:
    sys.exit('Unexpected Argon login template')
text = text.replace("{% include('themes/' + theme + '/login_background', { cfg: cfg }) %}", '')
if '<!-- Logo End -->' not in text:
    sys.exit('Unexpected Argon login branding')
text = text.replace('<!-- Logo End -->', "<!-- Logo End -->\n<h1 class=\"ceylon-login-title\">{{ _('Log in') }}</h1>\n<p class=\"ceylon-login-caption\">{{ _('Sign in to manage your router.') }}</p>")
text = text.replace('data-fallback="{{ media }}/img/argon.svg"', 'data-fallback="/luci-static/techdisk/ceylonwrt-icon.png"')
if 'class="icon" alt=""' not in text:
    sys.exit('Unexpected Argon logo accessibility markup')
text = text.replace('class="icon" alt=""', 'class="icon" alt="CeylonWRT"')
login.write_text(text, encoding='utf-8', newline='\n')
header = root / 'header.ut'
text = header.read_text(encoding='utf-8')
pattern = r'(<a class="brand"[^>]*>){{ hostname }}</a>'
text, count = re.subn(pattern, r'\1CeylonWRT</a>', text)
if count != 2:
    sys.exit('Unexpected Argon navigation template')
header.write_text(text, encoding='utf-8', newline='\n')
PY

cat "${REPO_ROOT}/branding/techdisk.css" >> "${OUT_FILES}/www/luci-static/argon/css/base.css"
cat "${REPO_ROOT}/branding/techdisk-admin.css" >> "${OUT_FILES}/www/luci-static/argon/css/admin.css"
head_meta="${OUT_FILES}/usr/share/ucode/luci/template/themes/argon/head_meta.ut"
grep -Fq ' - LuCI</title>' "$head_meta" || die "Unexpected Argon title template."
sed -i 's/ - LuCI<\/title>/ - CeylonWRT<\/title>/' "$head_meta"
printf '\n<link rel="icon" type="image/png" href="/luci-static/techdisk/ceylonwrt-icon.png">\n' >> "$head_meta"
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
