#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# CeylonWRT - Local & CI Static Quality Assurance Suite

set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
REPO_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
# shellcheck source=../scripts/lib/common.sh
source "${REPO_ROOT}/scripts/lib/common.sh"

ERRORS=0

# 1. Run public repository security, allowlist & size audit (bash-invoked for Windows safety)
bash "${REPO_ROOT}/scripts/security-audit.sh" || ERRORS=$((ERRORS + 1))

# 2. Shell syntax validation (Bash for build scripts; POSIX sh for router runtime scripts)
log_info "Validating Bash build automation scripts ..."
while IFS= read -r s; do
    if ! bash -n "$s"; then
        log_error "Bash syntax error: ${s#${REPO_ROOT}/}"
        ERRORS=$((ERRORS + 1))
    fi
done < <(find "${REPO_ROOT}/scripts" "${REPO_ROOT}/tests" -type f -name '*.sh')

log_info "Validating BusyBox/POSIX sh router runtime scripts ..."
ROUTER_SCRIPTS=(
    "files/usr/lib/lt72a-modem.sh"
    "files/usr/sbin/modemband-restore"
    "files/usr/sbin/modem-watchdog"
    "files/usr/sbin/modem-leds-monitor"
    "files/usr/sbin/wifi-led-monitor"
    "files/etc/init.d/modemband-restore"
    "files/etc/init.d/modem-watchdog"
    "files/etc/init.d/modem-leds"
    "files/etc/init.d/wifi-led"
    "files/etc/init.d/ttyd"
    "files/etc/hotplug.d/tty/95-modemband-restore"
    "files/etc/uci-defaults/99-techdisk-defaults"
    "files/etc/profile.d/techdisk-info.sh"
    "files/usr/share/modemband/17824055"
    "files/usr/share/3ginfo-lite/modem/usb/17824055"
    "packages/techdisk-lte-band-manager/files/usr/bin/modemband.sh"
    "scripts/router-acceptance-check.sh"
)
for rs in "${ROUTER_SCRIPTS[@]}"; do
    full="${REPO_ROOT}/${rs}"
    [ -f "$full" ] || { log_error "Missing router script: ${rs}"; ERRORS=$((ERRORS + 1)); continue; }
    if ! sh -n "$full"; then
        log_error "POSIX sh syntax error: ${rs}"
        ERRORS=$((ERRORS + 1))
    fi
done

# 3. Verify executable manifest entries all exist & verify pinned GPG key exists with valid SHA-256
log_info "Validating executable manifest and pinned OpenWrt GPG key ..."
load_project_config
while IFS= read -r ex; do
    [ -f "${REPO_ROOT}/${ex}" ] || { log_error "Missing file in config/executable-files.txt: ${ex}"; ERRORS=$((ERRORS + 1)); }
done < <(grep -Ev '^[[:space:]]*(#|$)' "${REPO_ROOT}/config/executable-files.txt")

verify_sha256 "${REPO_ROOT}/${OPENWRT_GPG_KEY_FILE}" "$OPENWRT_GPG_KEY_SHA256" || ERRORS=$((ERRORS + 1))

# 4. Validate package deduplication
DUPS="$(grep -Ev '^[[:space:]]*(#|$)' "${REPO_ROOT}/config/packages.txt" | sort | uniq -d || true)"
if [ -n "$DUPS" ]; then
    log_error "Duplicate package entries in config/packages.txt: ${DUPS}"
    ERRORS=$((ERRORS + 1))
fi

# 5. Validate JSON files if present
while IFS= read -r jf; do
    if command -v jq >/dev/null 2>&1; then
        jq empty "$jf" || { log_error "Invalid JSON: ${jf#${REPO_ROOT}/}"; ERRORS=$((ERRORS + 1)); }
    elif command -v node >/dev/null 2>&1; then
        node -e 'JSON.parse(require("fs").readFileSync(process.argv[1], "utf8"))' "$jf" || { log_error "Invalid JSON: ${jf#${REPO_ROOT}/}"; ERRORS=$((ERRORS + 1)); }
    elif command -v python3 >/dev/null 2>&1; then
        python3 -m json.tool "$jf" >/dev/null || { log_error "Invalid JSON: ${jf#${REPO_ROOT}/}"; ERRORS=$((ERRORS + 1)); }
    fi
done < <(find "$REPO_ROOT" -path "${REPO_ROOT}/.git" -prune -o -type f -name '*.json' -print)

# 6. Validate GitHub Actions workflow pinning (all external uses: must pin 40-hex commit SHA)
log_info "Checking GitHub Actions external SHA pinning ..."
while IFS= read -r wf; do
    if grep -E '^[[:space:]]*uses:[[:space:]]*[^./]' "$wf" | grep -Ev '@[0-9a-f]{40}([[:space:]]+#.*)?$' >/dev/null; then
        log_error "Unpinned GitHub Action reference in: ${wf#${REPO_ROOT}/}"
        ERRORS=$((ERRORS + 1))
    fi
done < <(find "${REPO_ROOT}/.github/workflows" -type f -name '*.yml')

# 7. Check the local branding assets and LuCI view.
logo="${REPO_ROOT}/files/www/luci-static/argon/img/argon.svg"
favicon="${REPO_ROOT}/files/www/luci-static/techdisk/favicon.svg"
for asset in "$logo" "$favicon" "${REPO_ROOT}/files/www/luci-static/techdisk/ceylonwrt-logo.png" \
    "${REPO_ROOT}/files/www/luci-static/techdisk/ceylonwrt-icon.png" \
    "${REPO_ROOT}/files/www/luci-static/techdisk/login-background.jpg" "${REPO_ROOT}/branding/techdisk.css" \
    "${REPO_ROOT}/files/www/luci-static/resources/view/techdisk/about.js"; do
    [ -s "$asset" ] || { log_error "Missing branding asset: ${asset#${REPO_ROOT}/}"; ERRORS=$((ERRORS + 1)); }
done
if [ -f "$logo" ] && [ -f "$favicon" ]; then
    svg_bytes=$(( $(wc -c < "$logo") + $(wc -c < "$favicon") ))
    if [ "$svg_bytes" -ge 65536 ]; then
        log_error "Branding SVG assets exceed the 64 KiB budget."
        ERRORS=$((ERRORS + 1))
    fi
fi
if grep -Eq 'https?://|@import' "${REPO_ROOT}/branding/techdisk.css" "${REPO_ROOT}/branding/techdisk-admin.css"; then
    log_error "Branding CSS must use local assets."
    ERRORS=$((ERRORS + 1))
fi
if command -v node >/dev/null 2>&1; then
    node --check "${REPO_ROOT}/files/www/luci-static/resources/view/techdisk/about.js" || ERRORS=$((ERRORS + 1))
    node --test "${REPO_ROOT}/tests/release-clearance.test.cjs" "${REPO_ROOT}/tests/branding.test.cjs" "${REPO_ROOT}/tests/sdk-apks.test.cjs" "${REPO_ROOT}/tests/source-inventory.test.cjs" "${REPO_ROOT}/tests/rc14-source-map.test.cjs" "${REPO_ROOT}/tests/rc14-binary-provenance.test.cjs" "${REPO_ROOT}/tests/rc14-release-source.test.cjs" || ERRORS=$((ERRORS + 1))
fi
if command -v python3 >/dev/null 2>&1 && python3 --version >/dev/null 2>&1; then
    python3 "${REPO_ROOT}/tests/stable-review-test.py" || ERRORS=$((ERRORS + 1))
    python3 "${REPO_ROOT}/tests/first-login.py" || ERRORS=$((ERRORS + 1))
    python3 "${REPO_ROOT}/tests/phase23-test.py" || ERRORS=$((ERRORS + 1))
    python3 "${REPO_ROOT}/tests/login-design-test.py" || ERRORS=$((ERRORS + 1))
    python3 "${REPO_ROOT}/tests/rc14-source-archive-test.py" || ERRORS=$((ERRORS + 1))
    python3 "${REPO_ROOT}/tests/build-evidence.py" || ERRORS=$((ERRORS + 1))
    python3 "${REPO_ROOT}/tests/phase72-remediation.py" || ERRORS=$((ERRORS + 1))
    python3 "${REPO_ROOT}/tests/phase73-evidence-verification.py" || ERRORS=$((ERRORS + 1))
    python3 "${REPO_ROOT}/tests/phase74a-remediation.py" || ERRORS=$((ERRORS + 1))
else
    log_info "Python login design tests skipped because python3 is unavailable."
fi

bash "${REPO_ROOT}/tests/wifi-defaults-test.sh" || ERRORS=$((ERRORS + 1))
bash "${REPO_ROOT}/tests/modem-safety-test.sh" || ERRORS=$((ERRORS + 1))
bash "${REPO_ROOT}/tests/security-audit-test.sh" || ERRORS=$((ERRORS + 1))
bash "${REPO_ROOT}/tests/build-helpers-test.sh" || ERRORS=$((ERRORS + 1))
bash "${REPO_ROOT}/tests/router-check-test.sh" || ERRORS=$((ERRORS + 1))

[ "$ERRORS" -eq 0 ] || die "Static QA suite FAILED with ${ERRORS} error(s)."
log_ok "Static QA suite PASSED."
