#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# TechDisk WRT - Build Host Environment Validator (Linux x86_64)

set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=lib/common.sh
source "${SCRIPT_DIR}/lib/common.sh"

MODE="${1:-imagebuilder}"

if [ "$(id -u)" -eq 0 ]; then
    log_warn "Running as root is discouraged for OpenWrt ImageBuilder/SDK builds."
fi

case "$(uname -s)-$(uname -m)" in
    Linux-x86_64)
        log_ok "Host platform supported: Linux x86_64"
        ;;
    *)
        die "Unsupported build host '$(uname -s)-$(uname -m)'. Official OpenWrt ImageBuilder/SDK requires Linux x86_64."
        ;;
esac

REQUIRED_CMDS=(
    bash curl tar zstd sha256sum gpg patch jq git python3 make gcc gawk unzip file rsync
)

if [ "$MODE" = "sdk" ]; then
    REQUIRED_CMDS+=(g++ perl find xargs)
fi

MISSING=0
for cmd in "${REQUIRED_CMDS[@]}"; do
    if ! command -v "$cmd" >/dev/null 2>&1; then
        log_error "Missing required host tool: ${cmd}"
        MISSING=$((MISSING + 1))
    fi
done

if command -v unsquashfs >/dev/null 2>&1; then
    log_ok "Found unsquashfs (SquashFS artifact inspection enabled)"
else
    log_warn "unsquashfs not found; install squashfs-tools for SquashFS content validation"
fi

[ "$MISSING" -eq 0 ] || die "Environment validation failed (${MISSING} missing tools)."

# Check free disk space (minimum 4 GiB for ImageBuilder, 12 GiB for SDK)
MIN_FREE_KB=4194304
[ "$MODE" = "sdk" ] && MIN_FREE_KB=12582912
AVAIL_KB="$(df -Pk "$REPO_ROOT" | awk 'NR==2 {print $4}')"
if [ "$AVAIL_KB" -lt "$MIN_FREE_KB" ]; then
    die "Insufficient disk space: $((AVAIL_KB / 1024)) MiB free, need at least $((MIN_FREE_KB / 1024)) MiB."
fi

log_ok "Build environment validation passed (mode=${MODE}, free=$((AVAIL_KB / 1024)) MiB)."
