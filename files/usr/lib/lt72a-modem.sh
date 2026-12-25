#!/bin/sh
# SPDX-License-Identifier: GPL-2.0-only
# CeylonWRT - Shared helper library for TOZED LT72-A (Unisoc SL8563, USB 1782:4055)
# Provides dynamic USB serial port discovery and flock-based AT command serialization.
# Compatible with OpenWrt BusyBox ash. Never modifies IMEI, calibration, or SIM identity.

LT72A_VID="1782"
LT72A_PID="4055"
LT72A_AT_LOCK="/var/lock/lt72a-at.lock"
LT72A_RESTORE_LOCK="/var/lock/modemband-restore.lock"

lt72a_find_usb_dir() {
    for d in /sys/bus/usb/devices/*; do
        [ -f "$d/idVendor" ] && [ -f "$d/idProduct" ] || continue
        if [ "$(cat "$d/idVendor" 2>/dev/null)" = "$LT72A_VID" ] && \
           [ "$(cat "$d/idProduct" 2>/dev/null)" = "$LT72A_PID" ]; then
            echo "$d"
            return 0
        fi
    done
    return 1
}

# Dynamically discover an AT port belonging to USB 1782:4055.
# Optional arg $1: preferred USB interface suffix ("1.11" or "1.13")
lt72a_detect_at_port() {
    pref="${1:-1.11}"
    usbdir="$(lt72a_find_usb_dir)" || return 1
    ncm_dev="$(uci -q get network.LTE.device 2>/dev/null || true)"
    # network.LTE.device normally names the /dev/lt72a-ncm symlink that the tty hotplug
    # script creates for interface :1.8, so resolve it before comparing it with the
    # /dev/ttyUSBx candidates below.
    ncm_real=""
    if [ -n "$ncm_dev" ]; then
        ncm_real="$(readlink -f "$ncm_dev" 2>/dev/null || true)"
    fi

    if [ "$pref" = "1.13" ]; then
        order="1.13 1.11"
    else
        order="1.11 1.13"
    fi

    for sfx in $order; do
        for t in "$usbdir"/*:"$sfx"/ttyUSB*; do
            [ -e "$t" ] || continue
            dev="/dev/$(basename "$t")"
            [ -c "$dev" ] && [ "$dev" != "$ncm_dev" ] && [ "$dev" != "$ncm_real" ] && {
                echo "$dev"
                return 0
            }
        done
    done

    # Fallback: any ttyUSB on this USB device other than the NCM control port
    for t in "$usbdir"/*/ttyUSB*; do
        [ -e "$t" ] || continue
        # Interface :1.8 is the NCM control port driven by netifd; never send AT commands to it.
        case "$t" in
            *:1.8/*) continue ;;
        esac
        dev="/dev/$(basename "$t")"
        [ -c "$dev" ] && [ "$dev" != "$ncm_dev" ] && [ "$dev" != "$ncm_real" ] && {
            echo "$dev"
            return 0
        }
    done

    return 1
}

# Dynamically discover the NCM control ttyUSB port (:1.8) for USB 1782:4055.
lt72a_detect_ncm_port() {
    usbdir="$(lt72a_find_usb_dir)" || return 1
    for t in "$usbdir"/*:1.8/ttyUSB*; do
        [ -e "$t" ] || continue
        dev="/dev/$(basename "$t")"
        [ -c "$dev" ] && {
            echo "$dev"
            return 0
        }
    done
    return 1
}

# Execute an AT command under blocking flock (max 8s wait) with 1 retry on URC collision.
# Usage: lt72a_at <port> <at_cmd> [expected_grep_pattern]
lt72a_at() {
    _port="$1"
    _cmd="$2"
    _expect="${3:-}"
    [ -c "$_port" ] || return 1

    mkdir -p /var/lock 2>/dev/null
    _attempt=0
    _out=""
    while [ "$_attempt" -lt 2 ]; do
        # A timed-out or failed command may already have printed a partial reply.
        if _out="$(timeout 8 flock -x "$LT72A_AT_LOCK" sms_tool -d "$_port" at "$_cmd" 2>/dev/null)"; then
            if [ -n "$_out" ] && { [ -z "$_expect" ] || printf '%s\n' "$_out" | grep -q "$_expect"; }; then
                printf '%s\n' "$_out"
                return 0
            fi
        fi
        _attempt=$((_attempt + 1))
        sleep 1
    done
    printf '%s\n' "$_out"
    return 1
}

# Return only the current access technology. The operator and identifiers stay private.
# The LT72-A can register and obtain an IPv4 lease on EDGE (AcT 3) as well as LTE (7).
lt72a_access_technology() {
    _cops="$(lt72a_at "$1" "AT+COPS?" "+COPS:")" || return 1
    printf '%s\n' "$_cops" | awk -F, '
        /^[[:space:]]*(ERROR|\+CM[ES] ERROR:)/ { bad = 1 }
        /^[[:space:]]*\+COPS:/ {
            replies++
            if (NF < 4) bad = 1
            act = $NF
            gsub(/^[[:space:]]+|[[:space:]]+$/, "", act)
        }
        END {
            if (bad || replies != 1 || act !~ /^[0-9]+$/) exit 1
            print act
        }'
}

# Execute an AT command under non-blocking flock (returns immediately if busy; the
# command itself is bounded to 8s, and the lock is released when it ends, so a stuck
# modem cannot hang the caller)
lt72a_at_trylock() {
    _port="$1"
    _cmd="$2"
    [ -c "$_port" ] || return 1
    mkdir -p /var/lock 2>/dev/null
    flock -n "$LT72A_AT_LOCK" timeout 8 sms_tool -d "$_port" at "$_cmd" 2>/dev/null
}

# netifd drops autostart on a manual disconnect. Unknown state is not consent.
lt72a_auto_allowed() {
    [ "$(uci -q get network.LTE.auto 2>/dev/null)" != 0 ] || return 1
    [ "$(ubus call network.interface.LTE status 2>/dev/null |
        jsonfilter -e '@.autostart' 2>/dev/null)" = true ]
}
