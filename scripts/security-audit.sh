#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# CeylonWRT - Public Repository Security, Allowlist & Hygiene Auditor

set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=lib/common.sh
source "${SCRIPT_DIR}/lib/common.sh"

FAILURES=0

# 1. Verify every top-level entry against config/publish-allowlist.txt
ALLOWLIST="${REPO_ROOT}/config/publish-allowlist.txt"
[ -f "$ALLOWLIST" ] || die "Publication allowlist missing: ${ALLOWLIST}"

log_info "Checking top-level entries against publication allowlist ..."
while IFS= read -r entry; do
    base="$(basename "$entry")"
    [ "$base" = ".git" ] && continue
    # Skip ephemeral local build dirs ignored by .gitignore
    case "$base" in
        build|dist|staging|dl|output|tmp) continue ;;
    esac
    check="$base"
    [ -d "$entry" ] && check="${base}/"
    if ! grep -Fxq "$check" "$ALLOWLIST"; then
        log_error "Disallowed path outside publication allowlist: ${check}"
        FAILURES=$((FAILURES + 1))
    fi
done < <(find "$REPO_ROOT" -mindepth 1 -maxdepth 1)

# 2. Check for forbidden filenames anywhere in the repository
log_info "Scanning for forbidden private/backup/key filenames ..."
while IFS= read -r bad; do
    log_error "Forbidden file detected: ${bad#${REPO_ROOT}/}"
    FAILURES=$((FAILURES + 1))
done < <(find "$REPO_ROOT" \
    -path "${REPO_ROOT}/.git" -prune -o \
    -path "${REPO_ROOT}/build" -prune -o \
    -path "${REPO_ROOT}/dist" -prune -o \
    -path "${REPO_ROOT}/staging" -prune -o \
    -type f \( \
        -name 'PROJECT_HANDOVER.md' -o \
        -name 'PHASE_*_REPORT*.md' -o \
        -name '*.key' -o \
        -name 'id_rsa*' -o \
        -name 'id_ed25519*' -o \
        -name 'known_hosts*' -o \
        -name 'shadow' -o \
        -name 'mtd*.bin' -o \
        -name 'factory.bin' -o \
        -name 'board.json' -o \
        -name 'urandom.seed' -o \
        -name '*.ipk' -o \
        -name '*.apk' -o \
        -name 'backup-*.tar.gz' \
    \) -print)

# 3. Scan tracked/public text files for sensitive patterns (report category & path ONLY, never value)
log_info "Scanning public text files for secrets, tokens, personal paths, and reference device IDs ..."
while IFS= read -r f; do
    rel="${f#${REPO_ROOT}/}"
    # Skip self (contains regex definitions)
    [ "$rel" = "scripts/security-audit.sh" ] && continue

    # Private key blocks: legacy (RSA/EC/DSA/OPENSSH), PKCS#8 (plain and ENCRYPTED) and PGP.
    # Tokens: GitHub (classic prefixes and fine-grained), AWS access key IDs, Slack tokens.
    if grep -Eq 'gh[pousr]_[A-Za-z0-9]{20,}|github_pat_[A-Za-z0-9_]{20,}|AKIA[0-9A-Z]{16}|xox[abprs]-[A-Za-z0-9-]{10,}|BEGIN ((OPENSSH|RSA|EC|DSA|ENCRYPTED|PGP) )?PRIVATE KEY' "$f"; then
        log_error "[SECRET/KEY] Potential token or private key detected in: ${rel}"
        FAILURES=$((FAILURES + 1))
    fi
    if grep -Eqi 'C:\\Users\\|/Users/[A-Za-z0-9._-]+/' "$f"; then
        log_error "[PERSONAL_PATH] Personal workstation path detected in: ${rel}"
        FAILURES=$((FAILURES + 1))
    fi
    if grep -Eqi 'dilu1212|HomeNET' "$f"; then
        log_error "[SENSITIVE_REF] Private reference credential or SSID detected in: ${rel}"
        FAILURES=$((FAILURES + 1))
    fi
    if grep -Eqi '([0-9a-f]{2}:){5}[0-9a-f]{2}' "$f"; then
        log_error "[MAC_ADDRESS] Hardcoded MAC address pattern detected in: ${rel}"
        FAILURES=$((FAILURES + 1))
    fi
done < <(find "$REPO_ROOT" \
    -path "${REPO_ROOT}/.git" -prune -o \
    -path "${REPO_ROOT}/build" -prune -o \
    -path "${REPO_ROOT}/dist" -prune -o \
    -path "${REPO_ROOT}/staging" -prune -o \
    -type f -exec grep -Iq . {} \; -print)

# 4. Enforce LF line endings and UTF-8 without BOM on all text files
log_info "Checking LF line endings and absence of UTF-8 BOM ..."
while IFS= read -r f; do
    rel="${f#${REPO_ROOT}/}"
    if grep -q $'\r' "$f"; then
        log_error "[CRLF] Non-LF line endings in: ${rel}"
        FAILURES=$((FAILURES + 1))
    fi
    bom="$(head -c 3 "$f" | od -An -tx1 | tr -d ' \n')"
    if [ "$bom" = "efbbbf" ]; then
        log_error "[BOM] UTF-8 BOM detected in: ${rel}"
        FAILURES=$((FAILURES + 1))
    fi
done < <(find "$REPO_ROOT" \
    -path "${REPO_ROOT}/.git" -prune -o \
    -path "${REPO_ROOT}/build" -prune -o \
    -path "${REPO_ROOT}/dist" -prune -o \
    -path "${REPO_ROOT}/staging" -prune -o \
    -type f -exec grep -Iq . {} \; -print)

# 5. Enforce repository source file size policy (>500 KiB warning, >1 MiB review gate)
log_info "Checking individual source file sizes (warn >500 KiB, fail >1 MiB) ..."
while IFS= read -r f; do
    rel="${f#${REPO_ROOT}/}"
    fsize="$(wc -c < "$f" | tr -d '[:space:]')"
    if [ "$fsize" -gt 1048576 ]; then
        log_error "[SIZE_GATE] File exceeds 1 MiB review threshold (${fsize} B): ${rel}"
        FAILURES=$((FAILURES + 1))
    elif [ "$fsize" -gt 512000 ]; then
        log_warn "[SIZE_WARN] File exceeds 500 KiB (${fsize} B): ${rel}"
    fi
done < <(find "$REPO_ROOT" \
    -path "${REPO_ROOT}/.git" -prune -o \
    -path "${REPO_ROOT}/build" -prune -o \
    -path "${REPO_ROOT}/dist" -prune -o \
    -path "${REPO_ROOT}/staging" -prune -o \
    -type f -print)

if [ "$FAILURES" -gt 0 ]; then
    die "Security and hygiene audit FAILED with ${FAILURES} issue(s)."
fi

log_ok "Public repository security and hygiene audit PASSED."
