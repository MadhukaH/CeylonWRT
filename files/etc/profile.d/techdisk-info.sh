# SPDX-License-Identifier: GPL-2.0-only
# Display live system information for interactive login shells.
case "$-" in
    *i*)
        if [ -r /etc/openwrt_release ]; then
            . /etc/openwrt_release
            printf ' %s\n' "${DISTRIB_DESCRIPTION:-OpenWrt}"
        fi
        printf ' Kernel: %s\n' "$(uname -r)"
        [ ! -r /tmp/sysinfo/model ] || printf ' Hardware: %s\n' "$(cat /tmp/sysinfo/model)"
        printf '\n'
        ;;
esac
