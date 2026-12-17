#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# TechDisk WRT - Safe Build Artifact Cleanup (Restricted Strictly to Repo Build Dirs)

set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=lib/common.sh
source "${SCRIPT_DIR}/lib/common.sh"

KEEP_DL="${1:-}"

for target in "${REPO_ROOT}/staging" "${REPO_ROOT}/dist"; do
    assert_in_repo "$target"
    if [ -d "$target" ]; then
        rm -rf "$target"
        log_ok "Removed ${target#${REPO_ROOT}/}"
    fi
done

if [ "$KEEP_DL" = "--keep-downloads" ]; then
    for sub in imagebuilder sdk sdk-packages sdk-sources patch-extract sqfs-inspect; do
        target="${REPO_ROOT}/build/${sub}"
        assert_in_repo "$target"
        [ -d "$target" ] && rm -rf "$target"
    done
    log_ok "Cleaned build working directories (preserved build/dl)."
else
    target="${REPO_ROOT}/build"
    assert_in_repo "$target"
    [ -d "$target" ] && rm -rf "$target"
    log_ok "Removed build/"
fi
