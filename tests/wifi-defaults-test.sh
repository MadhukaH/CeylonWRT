#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Exercise first-boot Wi-Fi provisioning without changing host networking.
set -euo pipefail
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
src="$root/files/etc/uci-defaults/99-techdisk-defaults"
tmp="$(mktemp -d)"
trap 'rm -rf -- "$tmp"' EXIT

sed -n '/^generate_wifi_psk() {/,/^}/p' "$src" | sed "s|/proc/sys/kernel/random/uuid|$tmp/uuid|g" > "$tmp/functions"
sed -n '/^wifi_set() {/,/^}/p; /^configure_ap_iface() {/,/^}/p' "$src" >> "$tmp/functions"
# shellcheck source=/dev/null
source "$tmp/functions"

dd() { return "$DD_FAIL"; }
uci() {
    if [[ "$2" == *".$FAIL_OPTION="* && -n "$FAIL_OPTION" ]]; then return 1; fi
    printf '%s\n' "$2" >> "$tmp/uci-calls"
}
config_get() {
    local value=""
    case "$3:$2" in
        device:ap24) value=radio24 ;;
        device:ap5) value=radio5 ;;
        band:radio24) value=2g ;;
        band:radio5) value=5g ;;
    esac
    printf -v "$1" '%s' "$value"
}

DD_FAIL=0
FAIL_OPTION=
printf '%s\n' '12345678-1234-4abc-9def-123456789abc' > "$tmp/uuid"
WIFI_PSK="$(generate_wifi_psk)"
[[ "$WIFI_PSK" == '12345678-1234-4abc-9def-123456789abc' ]]
WIFI_CONFIG_FAILED=0
configure_ap_iface ap24
configure_ap_iface ap5
grep -Fxq 'wireless.ap24.ssid=CeylonWRT_2.4G' "$tmp/uci-calls"
grep -Fxq 'wireless.ap5.ssid=CeylonWRT_5G' "$tmp/uci-calls"
grep -Fxq 'wireless.ap24.encryption=psk2+ccmp' "$tmp/uci-calls"
grep -Fxq "wireless.ap5.key=$WIFI_PSK" "$tmp/uci-calls"
grep -Fxq 'wireless.ap24.disabled=0' "$tmp/uci-calls"
grep -Fxq 'wireless.ap5.disabled=0' "$tmp/uci-calls"

for FAIL_OPTION in key encryption ssid; do
    : > "$tmp/uci-calls"
    WIFI_CONFIG_FAILED=0
    if configure_ap_iface ap24; then echo "Expected failure: $FAIL_OPTION"; exit 1; fi
    [[ "$WIFI_CONFIG_FAILED" == 1 ]]
    if grep -Fxq 'wireless.ap24.disabled=0' "$tmp/uci-calls"; then
        echo "AP enabled after $FAIL_OPTION failure"
        exit 1
    fi
done
printf '%s\n' 'invalid' > "$tmp/uuid"
if generate_wifi_psk >/dev/null; then echo 'Invalid UUID accepted'; exit 1; fi
DD_FAIL=1
if generate_wifi_psk >/dev/null; then echo 'Random initialization failure ignored'; exit 1; fi
# Exercise mode repair and fail closed without touching the host configuration.
sed -n '/^protect_wireless() {/,/^}/p' "$src" | sed "s|/etc/config/wireless|$tmp/wireless|g" > "$tmp/protect"
(
    # shellcheck source=/dev/null
    source "$tmp/protect"
    fail_setup() { exit 1; }
    if (protect_wireless); then exit 1; fi
    printf 'retained' > "$tmp/wireless"
    chmod() { printf '%s %s\n' "$1" "$2" > "$tmp/mode"; }
    protect_wireless
    grep -Fxq "0600 $tmp/wireless" "$tmp/mode"
    [[ "$(cat "$tmp/wireless")" == retained ]]
    chmod() { return 1; }
    if (protect_wireless); then exit 1; fi
)
awk '/^protect_wireless$/ { guarded=1 }
     /techdisk.meta.initialized/ { upgrade=guarded }
     /uci commit wireless/ { getline; fresh=($1=="protect_wireless") }
     END { exit !(upgrade && fresh) }' "$src"
echo 'Wi-Fi defaults tests passed.'
