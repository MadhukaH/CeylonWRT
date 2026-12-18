#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Prove that scripts/security-audit.sh rejects private key blocks and tokens it must catch,
# keeps accepting public material, and never echoes a matched secret value.
set -euo pipefail
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
tmp="$(mktemp -d)"
trap 'rm -rf -- "$tmp"' EXIT

# Minimal repository layout: the auditor derives its root from scripts/lib/common.sh.
# Audit output is kept outside the fixture repository so it is not itself audited.
repo="$tmp/repo"
mkdir -p "$repo/scripts/lib" "$repo/config" "$repo/docs"
cp "$root/scripts/security-audit.sh" "$repo/scripts/"
cp "$root/scripts/lib/common.sh" "$repo/scripts/lib/"
cp "$root/config/publish-allowlist.txt" "$repo/config/"

audit() { bash "$repo/scripts/security-audit.sh" >"$tmp/out" 2>&1; }

printf 'harmless fixture\n' > "$repo/docs/fixture.txt"
audit || { echo 'Security audit rejected a clean fixture tree' >&2; cat "$tmp/out" >&2; exit 1; }

# Fixtures are assembled at run time so that this file never contains a literal secret.
check_rejected() {
    printf '%s\n' "$2" > "$repo/docs/fixture.txt"
    if audit; then
        echo "Security audit accepted a forbidden fixture: $1" >&2
        exit 1
    fi
    grep -q 'SECRET/KEY' "$tmp/out" || {
        echo "Security audit failed for an unexpected reason: $1" >&2
        cat "$tmp/out" >&2
        exit 1
    }
    if grep -qF -- "$2" "$tmp/out"; then
        echo "Security audit echoed a matched value: $1" >&2
        exit 1
    fi
}

check_accepted() {
    printf '%s\n' "$2" > "$repo/docs/fixture.txt"
    audit || {
        echo "Security audit rejected public material: $1" >&2
        cat "$tmp/out" >&2
        exit 1
    }
}

key_word='PRIVATE KEY'
for kind in '' 'RSA ' 'EC ' 'DSA ' 'OPENSSH ' 'ENCRYPTED ' 'PGP '; do
    check_rejected "${kind:-PKCS#8 }private key block" "-----BEGIN ${kind}${key_word}-----"
done

gh_kind='p'
slack_kind='b'
body="$(printf '%036d' 7)"
check_rejected 'GitHub classic token' "gh${gh_kind}_${body}"
check_rejected 'GitHub OAuth token' "gho_${body}"
check_rejected 'GitHub fine-grained token' "github_pat_${body}"
check_rejected 'AWS access key ID' "AKIA$(printf '%016d' 7 | tr '0-9' 'A-J')"
check_rejected 'Slack token' "xox${slack_kind}-${body}"

check_accepted 'PGP public key block' '-----BEGIN PGP PUBLIC KEY BLOCK-----'
check_accepted 'certificate' '-----BEGIN CERTIFICATE-----'
check_accepted 'public key' '-----BEGIN PUBLIC KEY-----'

echo 'Security audit tests passed.'
