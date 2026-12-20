#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# board_detect runs before uci-defaults. Never queue a firewall edit in the
# S12 PRO board recipe. The LTE zone is managed by 99-techdisk-defaults.
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=lib/common.sh
source "${SCRIPT_DIR}/lib/common.sh"

original="${1:?original board script cache path required}"
destination="${2:?output directory required}/etc/board.d/02_network"
download_verified \
    'https://raw.githubusercontent.com/openwrt/openwrt/981c978eff636fc7d81f0ed17b00e2a6317c949a/target/linux/ramips/mt7621/base-files/etc/board.d/02_network' \
    "$original" 287b0fad2aca1f1c5893f021fdf0f8386180b431a526679fbe80de3879c134fd
mkdir -p "$(dirname "$destination")"
# Remove exactly the stock append. Keep the LAN map, modem and other boards.
grep -Fvx "$(printf '\t\t')uci add_list firewall.@zone[1].network='wwan'" "$original" > "$destination"
verify_sha256 "$destination" fb94d98094e5e849cc1288e41c399ee900468e3691fc16af5853a9b699b46a53
sh -n "$destination"
chmod 0644 "$destination"
