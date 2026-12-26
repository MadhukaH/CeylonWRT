#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
set -euo pipefail
tmp="$(mktemp -d)"
trap 'rm -rf -- "$tmp"' EXIT
sed -n '/^ncm_read_vendor() {/,/^}/p' "$1" > "$tmp/vendor.sh"
# shellcheck disable=SC1091
. "$tmp/vendor.sh"
sleep() { :; }
gcom() {
    echo call >> "$tmp/count"
    case "$scenario" in
        mixed) printf '\r\n+CEREG: 1\r\nAT+CGMI\r\n+CGMI: Spreadtrum Communications\r\nOK\r\n' ;;
        retry) if [[ $(wc -l < "$tmp/count") -lt 2 ]]; then echo '+CEREG: 1'; else echo SPREADTRUM; fi ;;
        errors) printf 'AT+CGMI\r\nERROR\r\n+IMSREGADDR: test\r\nOK\r\n' ;;
        failed) echo spreadtrum; return 1 ;;
        quoted) printf '"ZTE CORPORATION"\r\n' ;;
    esac
}
for scenario in mixed retry errors failed quoted; do
    : > "$tmp/count"
    vendor="$(ncm_read_vendor /dev/null || :)"
    case "$scenario" in
        mixed) [[ $vendor == spreadtrum ]] ;;
        retry) [[ $vendor == spreadtrum && $(wc -l < "$tmp/count") -eq 2 ]] ;;
        errors|failed) [[ -z $vendor && $(wc -l < "$tmp/count") -eq 3 ]] ;;
        quoted) [[ $vendor == '"zte' ]] ;;
    esac
done
echo "NCM manufacturer tests passed."
