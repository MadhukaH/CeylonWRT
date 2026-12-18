#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Exercise the input-validation helpers that guard build parameters.
set -euo pipefail
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
# shellcheck source=../scripts/lib/common.sh
source "$root/scripts/lib/common.sh"

accepts() { (assert_valid_version "$1") >/dev/null 2>&1; }

for good in 1.0.0 1.0.0-rc14 2.10.3 0.9.12-beta.1; do
    accepts "$good" || { echo "Valid version rejected: $good" >&2; exit 1; }
done
for bad in '' 1 1.0 v1.0.0 1.0.0- '1.0.0 ' ' 1.0.0' $'1.0.0\nextra' $'extra\n1.0.0' '1.0.0;id' '1.0.0-$(id)'; do
    if accepts "$bad"; then echo "Invalid version accepted: $(printf '%q' "$bad")" >&2; exit 1; fi
done

(assert_allowlisted device tozed_zlt-s12-pro "tozed_zlt-s12-pro") >/dev/null 2>&1 || {
    echo 'Allowlisted value rejected' >&2; exit 1; }
if (assert_allowlisted device other "tozed_zlt-s12-pro") >/dev/null 2>&1; then
    echo 'Value outside allowlist accepted' >&2; exit 1
fi
if (assert_allowlisted device tozed "tozed_zlt-s12-pro") >/dev/null 2>&1; then
    echo 'Partial allowlist match accepted' >&2; exit 1
fi

echo 'Build helper tests passed.'
