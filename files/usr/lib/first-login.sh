# SPDX-License-Identifier: GPL-2.0-only
# Missing, duplicate and locked records must never become enrollment targets.
root_state() {
    awk -F: '
        $1=="root" {
            n++
            if (NF==9 && $2=="") state="empty"
            if (NF==9 && $2 ~ /^\$[^$]+\$.+\$.+$/) state="ready"
        }
        END { if(n==1 && state!="") print state; else print "blocked" }
    ' /etc/shadow
}

setup_ip() {
    local addr
    addr=$(uci -q get network.lan.ipaddr) || return 1
    addr=${addr%%/*}
    case "$addr" in ''|0.*|*[!0-9.]*) return 1 ;; esac
    printf '%s\n' "$addr"
}

start_setup() {
    local ip
    ip=$(setup_ip) || return 1
    config_load uhttpd
    config_get UHTTPD_KEY main key /etc/uhttpd.key
    config_get UHTTPD_CERT main cert /etc/uhttpd.crt
    if [ ! -s "$UHTTPD_KEY" ] || [ ! -s "$UHTTPD_CERT" ]; then
        config_foreach generate_keys cert
    fi
    [ -s "$UHTTPD_KEY" ] && [ -s "$UHTTPD_CERT" ] || return 1
    procd_open_instance enrollment
    procd_set_param command "$UHTTPD_BIN" -f -c /dev/null -D -S -R -h /usr/share/first-login \
        -x /cgi-bin -s "$ip:443" -C "$UHTTPD_CERT" -K "$UHTTPD_KEY"
    procd_set_param respawn
    procd_close_instance
}
