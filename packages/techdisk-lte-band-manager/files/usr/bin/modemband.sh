#!/bin/sh
# SPDX-License-Identifier: GPL-2.0-only
# Copyright (C) 2026 CeylonWRT (https://github.com/MadhukaH/CeylonWRT)
#
# CeylonWRT - Independent Clean-Room LTE Band Manager (/usr/bin/modemband.sh)
# Implements the CLI and JSON contract used by luci-app-modemband (MIT) and
# modemband-restore without any dependency on unlicensed upstream scripts.
# Strictly BusyBox ash compatible.

MODEM_DIR="/usr/share/modemband"

_band_description() {
    case "$1" in
        1)  echo "FDD 2100 MHz" ;;
        3)  echo "FDD 1800 MHz" ;;
        5)  echo "FDD 850 MHz" ;;
        7)  echo "FDD 2600 MHz" ;;
        8)  echo "FDD 900 MHz" ;;
        20) echo "FDD 800 MHz" ;;
        28) echo "FDD 700 MHz" ;;
        38) echo "TDD 2600 MHz" ;;
        40) echo "TDD 2300 MHz" ;;
        41) echo "TDD 2500 MHz" ;;
        *)  echo "LTE Band $1" ;;
    esac
}

_detect_handler() {
    for d in /sys/bus/usb/devices/*; do
        [ -f "$d/idVendor" ] && [ -f "$d/idProduct" ] || continue
        vid="$(cat "$d/idVendor" 2>/dev/null | tr 'A-Z' 'a-z')"
        pid="$(cat "$d/idProduct" 2>/dev/null | tr 'A-Z' 'a-z')"
        [ -n "$vid" ] && [ -n "$pid" ] || continue
        if [ -f "${MODEM_DIR}/${vid}${pid}" ]; then
            echo "${MODEM_DIR}/${vid}${pid}"
            return 0
        fi
    done
    return 1
}

_print_help() {
    cat <<'EOF'
Usage: modemband.sh <command> [args]
Commands:
  getinfo               Print detected modem model
  getsupportedbands     Print supported LTE band numbers
  getbands              Print currently active LTE band numbers
  setbands <bands>      Apply LTE band selection (or 'default')
  json                  Output modem, supported, and enabled bands as JSON
  help                  Show this message
EOF
}

_json_escape() {
    printf '%s' "$1" | sed 's/\\/\\\\/g; s/"/\\"/g'
}

_print_json() {
    _modem="$(getinfo 2>/dev/null || echo "Unknown")"
    _sup="$(getsupportedbands 2>/dev/null || true)"
    _ena="$(getbands 2>/dev/null)" || _ena=""
    if [ -z "$_ena" ]; then
        sleep 1
        _ena="$(getbands 2>/dev/null)" || _ena=""
    fi

    if [ -z "$_sup" ]; then
        echo "No supported modem was found"
        return 1
    fi

    printf '{"modem":"%s","supported":[' "$(_json_escape "$_modem")"
    _first=1
    for _b in $_sup; do
        case "$_b" in
            ''|*[!0-9]*) continue ;;
        esac
        [ "$_first" -eq 1 ] && _first=0 || printf ','
        printf '{"band":%s,"txt":"%s"}' "$_b" "$(_json_escape "$(_band_description "$_b")")"
    done
    printf '],"enabled":['
    _first=1
    for _b in $_ena; do
        case "$_b" in
            ''|*[!0-9]*) continue ;;
        esac
        [ "$_first" -eq 1 ] && _first=0 || printf ','
        printf '%s' "$_b"
    done
    printf ']}\n'
    return 0
}

CMD="${1:-help}"

if [ "$CMD" = "help" ] || [ "$CMD" = "-h" ] || [ "$CMD" = "--help" ]; then
    _print_help
    exit 0
fi

HANDLER="$(_detect_handler || true)"
if [ -z "$HANDLER" ] || [ ! -r "$HANDLER" ]; then
    echo "No supported modem was found"
    exit 1
fi

# shellcheck disable=SC1090
. "$HANDLER"

case "$CMD" in
    getinfo)
        getinfo
        ;;
    getsupportedbands)
        getsupportedbands
        ;;
    getbands)
        getbands
        ;;
    setbands)
        shift
        setbands "$*"
        ;;
    json)
        _print_json
        ;;
    *)
        _print_help >&2
        exit 1
        ;;
esac
