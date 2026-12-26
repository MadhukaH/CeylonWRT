#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Exercise restore decisions with simulated modem responses.
set -euo pipefail
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
tmp="$(mktemp -d)"
trap 'rm -rf -- "$tmp"' EXIT
export TEST_DIR="$tmp"
mkdir -p "$tmp/bin"
if [[ "$OSTYPE" == msys* ]]; then
    export MSYS="${MSYS:+$MSYS }winsymlinks:sys"
fi
sed -e "s|/var/lock|$tmp/lock|g" "$root/files/usr/lib/lt72a-modem.sh" > "$tmp/lib.sh"
sed -e 's|/usr/lib/lt72a-modem.sh|/dev/null|' -e "s|/var/lock|$tmp/lock|g" \
    "$root/files/usr/share/modemband/17824055" > "$tmp/handler.sh"

sed -e 's|/usr/lib/lt72a-modem.sh|/dev/null|' \
    -e "s|/usr/bin/modemband.sh|$tmp/bin/modemband.sh|g" \
    -e 's|/sbin/ifup|fake_ifup|g' \
    "$root/files/usr/sbin/modemband-restore" |
    sed '/# Prevent concurrent execution/,$d' > "$tmp/restore.sh"

cat > "$tmp/bin/modemband.sh" <<'EOF'
#!/bin/sh
echo "$1" >> "$TEST_DIR/calls"
case "$1" in
    getbands)
        # Exercise the real decoder, including its distinction between malformed and zero.
        [ "$SCENARIO" != invalid ] || { echo ERROR; exit 0; }
        [ "$SCENARIO" != empty ] || exit 0
        lt72a_detect_at_port() { echo /dev/null; }
        lt72a_at() {
            if [ -f "$TEST_DIR/applied" ]; then
                case "$SCENARIO" in
                    verify_failed) return 1 ;;
                    verify_zero) echo '+SPLBAND: 0,0,0,0,0' ;;
                    zero_custom) echo '+SPLBAND: 0,128,0,4,0' ;;
                    *) echo '+SPLBAND: 0,128,0,132,0' ;;
                esac
                return
            fi
            case "$SCENARIO" in
                query_failed) echo '+SPLBAND: 0,0,0,0,0'; return 1 ;;
                truncated) echo '+SPLBAND: 0,0,0,0' ;;
                zero_busy)
                    [ "$(wc -l < "$TEST_DIR/calls")" -ne 2 ] || return 1
                    echo '+SPLBAND: 0,0,0,0,0' ;;
                zero_transient|zero_then_error)
                    if [ -e "$TEST_DIR/seen" ]; then
                        [ "$SCENARIO" != zero_then_error ] || return 1
                        echo '+SPLBAND: 0,128,0,132,0'
                    else
                        : > "$TEST_DIR/seen"
                        echo '+SPLBAND: 0,0,0,0,0'
                    fi ;;
                late_zero)
                    if [ -e "$TEST_DIR/seen" ]; then
                        echo '+SPLBAND: 0,0,0,0,0'
                    else
                        : > "$TEST_DIR/seen"
                        echo '+SPLBAND: 0,128,0,132,0'
                    fi ;;
                zero_*|verify_zero) echo '+SPLBAND: 0,0,0,0,0' ;;
                match) echo '+SPLBAND: 0,128,0,132,0' ;;
                *) echo '+SPLBAND: 0,0,0,132,0' ;;
            esac
        }
        . "$TEST_DIR/handler.sh"
        getbands
        ;;
    setbands)
        [ "$MODEMBAND_NO_SAVE" = 1 ] || exit 1
        [ "$SCENARIO" != apply_failed ] || exit 1
        echo "$2" > "$TEST_DIR/applied"
        ;;
    *) exit 1 ;;
esac
EOF
chmod +x "$tmp/bin/modemband.sh"

run_case() (
    SCENARIO="$1"
    export SCENARIO
    rm -f -- "$tmp/calls" "$tmp/applied" "$tmp/seen" "$tmp/ifup" "$tmp/polls" "$tmp/log"
    # shellcheck disable=SC1091
    . "$tmp/lib.sh"
    lt72a_detect_at_port() { echo /dev/null; }
    lt72a_at() {
        [ "$SCENARIO" != not_ready ] || return 1
        case "$2" in
            'AT+CPIN?')
                if [ "$SCENARIO" = sim_locked ]; then echo '+CPIN: SIM PIN'; return; fi
                echo '+CPIN: READY'; return ;;
            'AT+CFUN?')
                if [ "$SCENARIO" = radio_off ]; then echo '+CFUN: 0'; return; fi
                if [ "$SCENARIO" = delayed_radio ] && [ ! -e "$tmp/seen" ]; then
                    : > "$tmp/seen"; echo '+CFUN: 0'; return
                fi
                echo '+CFUN: 1'; return ;;
        esac
        [ "$2" = 'AT+COPS?' ] || return 0
        echo poll >> "$tmp/polls"
        case "$SCENARIO" in
            zero_unknown) echo '+COPS: 0,0,"operator"'; return ;;
            zero_act16) act=16 ;;
            zero_edge) act=3 ;;
            zero_reselect) if [ "$(wc -l < "$tmp/polls")" -eq 1 ]; then act=3; else act=7; fi ;;
            *) act=7 ;;
        esac
        printf '+COPS: 0,0,"operator",%s\r\n' "$act"
    }
    uci() {
        case "$SCENARIO" in
            zero_custom) echo '40,3' ;;
            zero_bad_saved) echo '7' ;;
            zero_no_saved) return 1 ;;
            *) echo '3 8 40' ;;
        esac
    }
    ubus() { echo '{"up":true}'; }
    jsonfilter() { cat >/dev/null; echo true; }
    fake_ifup() { echo "$*" >> "$tmp/ifup"; }
    logger() { echo "$*" >> "$tmp/log"; }
    sleep() { :; }
    # shellcheck disable=SC1091
    source "$tmp/restore.sh"
    result=0
    run_restore || result=$?
    [ ! -f "$tmp/ifup" ] || return 1
    case "$SCENARIO" in
        not_ready) [ ! -e "$tmp/calls" ] && [ "$result" -eq 0 ] ;;
        sim_locked|radio_off|query_failed|invalid|empty|truncated|zero_then_error|zero_no_saved|zero_bad_saved)
            [ "$result" -ne 0 ] && ! grep -q setbands "$tmp/calls" ;;
        apply_failed|verify_zero|verify_failed)
            [ "$result" -ne 0 ] && [ "$(grep -c setbands "$tmp/calls")" -eq 1 ] ;;
        match|zero_transient) [ "$result" -eq 0 ] && ! grep -q setbands "$tmp/calls" ;;
        mismatch|delayed_radio) [ "$result" -eq 0 ] && grep -q setbands "$tmp/calls" ;;
        late_zero) [ "$result" -eq 0 ] && [ "$(cat "$tmp/applied")" = '3 8 40' ] &&
            [ "$(cat "$tmp/calls")" = $'getbands\ngetbands\ngetbands\ngetbands\nsetbands\ngetbands' ] ;;
        zero_act16) [ "$result" -eq 0 ] && grep -q "AcT 16" "$tmp/log" &&
            ! grep -q "LTE access confirmed" "$tmp/log" ;;
        zero_reselect) [ "$result" -eq 0 ] && [ "$(wc -l < "$tmp/polls")" -eq 2 ] &&
            [ "$(grep -c setbands "$tmp/calls")" -eq 1 ] && grep -q 'LTE access confirmed' "$tmp/log" ;;
        zero_edge|zero_unknown)
            [ "$result" -ne 0 ] && [ "$(wc -l < "$tmp/polls")" -eq 4 ] &&
                [ "$(grep -c setbands "$tmp/calls")" -eq 1 ] &&
                ! grep -q 'LTE access confirmed' "$tmp/log" &&
                { [ "$SCENARIO" != zero_edge ] || grep -q 'still on EDGE' "$tmp/log"; } ;;
        zero_busy) [ "$result" -eq 0 ] && [ "$(cat "$tmp/applied")" = '3 8 40' ] &&
            [ "$(cat "$tmp/calls")" = $'getbands\ngetbands\ngetbands\ngetbands\nsetbands\ngetbands' ] ;;
        zero_default|zero_custom)
            expected='3 8 40'
            [ "$SCENARIO" != zero_custom ] || expected='3 40'
            [ "$result" -eq 0 ] && [ "$(cat "$tmp/applied")" = "$expected" ] &&
                [ "$(cat "$tmp/calls")" = $'getbands\ngetbands\ngetbands\nsetbands\ngetbands' ] ;;
    esac
)
for scenario in sim_locked radio_off delayed_radio not_ready query_failed invalid empty truncated apply_failed match mismatch \
    late_zero zero_act16 zero_reselect zero_edge zero_unknown \
    zero_busy zero_default zero_custom zero_transient zero_then_error zero_no_saved zero_bad_saved verify_zero verify_failed; do
    run_case "$scenario" || { echo "Restore test failed: $scenario" >&2; exit 1; }
done

# Test the raw modem contract separately, including the legacy empty CLI result.
(
    lt72a_detect_at_port() { echo /dev/null; }
    lt72a_at() { printf '%s\n' "$reply"; }
    # shellcheck disable=SC1091
    . "$tmp/handler.sh"
    reply=$'AT+SPLBAND=0\r\n+SPLBAND: 0, 0, 0, 0, 0\r\nOK\r'
    public="$(MODEMBAND_REPORT_ZERO=0 getbands)"
    [ -z "$public" ]
    [ "$(MODEMBAND_REPORT_ZERO=1 getbands)" = zero-mask ]
    reply=$'+SPLBAND: 0, 0128, 0, 0132, 0\r\nOK\r'
    [ "$(getbands)" = '3 8 40' ]
    reply='+SPLBAND: 32768,32768,32768,32768,32768'
    [ "$(getbands)" = '16 32 48 64 80' ]
    for raw in '' '0,0,0,0' '0,,0,0,0' '0,0,0,0,0,' '0,0,0,0,0,0' '0,0,0,0,-1' \
        '0,0,0,65536,0' '0,0,0,1 2,0' '0,0,0,ERROR,0' $'0,0,0,0,0\r\nERROR' \
        $'0,0,0,0,0\r\n+SPLBAND: 0,128,0,132,0'; do
        reply="+SPLBAND: $raw"
        if decoded="$(MODEMBAND_REPORT_ZERO=1 getbands)" || [ -n "$decoded" ]; then
            echo "Malformed band reply produced a result: '$raw'" >&2
            exit 1
        fi
    done
)

# Exercise the registration stage alone. No interface recovery commands run here.
sed -n '/^# Stage 2:/,/^# End registration/p' "$root/files/usr/sbin/modem-watchdog" | sed "s|/dev/lt72a-at|$tmp/at-link|g" > "$tmp/registration.sh"
watchdog_status() (
    # shellcheck disable=SC1091
    . "$tmp/lib.sh"
    lt72a_detect_at_port() { echo /dev/null; }
    lt72a_at() {
        case "$2" in
            'AT+CPIN?') echo '+CPIN: READY' ;;
            'AT+CEREG?') echo "+CEREG: 2,1,\"1234\",\"12345678\",$rat" ;;
            'AT+COPS?') echo "+COPS: 0,0,\"operator\",$rat" ;;
            *) return 1 ;;
        esac
    }
    logger() { echo "$*"; }
    rat="$1"
    # shellcheck disable=SC1091
    . "$tmp/registration.sh"
)
[[ "$(watchdog_status 3)" == *"registered on EDGE"* ]]
[[ "$(watchdog_status 16)" == *"AcT 16"* ]]
[[ "$(watchdog_status 7)" == *"LTE SIM registered"* ]]
[[ "$(watchdog_status '')" == *"technology unconfirmed"* ]]

# Exercise the real data-link decision with a mock netifd and sysfs.
mkdir -p "$tmp/net/usb0"
sed -n '/^# Stage 3:/,$p' "$root/files/usr/sbin/modem-watchdog" |
    sed -e "s|/sys/class/net|$tmp/net|g" -e 's|/sbin/ifdown|mock_down|g' \
        -e 's|/sbin/ifup|mock_up|g' -e 's|[.] /lib/netifd/netifd-proto.sh|:|g' > "$tmp/data.sh"
data_case() (
    # Supply the generated watchdog stage with this test case's environment.
    export IFACE=LTE MAX_ATTEMPTS=3 RETRY_DELAY=20 ncm_dev=/dev/null
    export LT72A_RESTORE_LOCK="$tmp/restore.lock"
    scenario=$1
    export reg_stat=1
    set -- --startup
    : > "$tmp/waits"
    : > "$tmp/actions"
    tick=0
    state() {
        echo "$1" > "$tmp/net/usb0/operstate"
        echo "$2" > "$tmp/net/usb0/carrier"
    }
    state up 1
    case "$scenario" in
        stale|permanent|locked|disabled) state down 0 ;;
        unregistered) reg_stat=2; state up 0 ;;
        late_lease|carrier) state up 0 ;;
    esac
    logger() { :; }
    flock() { [ "$scenario" != locked ]; }
    sleep() {
        tick=$((tick+1))
        echo "$1" >> "$tmp/waits"
        if [ "$scenario" = delayed ] && [ "$tick" -ge 3 ]; then scenario=healthy; fi
        if [ "$scenario" = late_lease ] && [ "$tick" -eq 2 ]; then state up 1; fi
    }
    uci() { echo 1; }
    lt72a_auto_allowed() { [ "$scenario" != disabled ]; }
    proto_set_available() { echo "$*" > "$tmp/available"; }
    mock_down() { echo "$tick" > "$tmp/tick"; echo "down $1" >> "$tmp/actions"; }
    mock_up() { echo "up $1" >> "$tmp/actions"; if [ "$scenario" != permanent ]; then state up 1; scenario=healthy; fi; }
    ubus() {
        if [ -s "$tmp/actions" ] && [ "$scenario" != permanent ]; then scenario=healthy; fi
        case "$2" in
            network.interface.LTE) echo parent ;;
            network.interface.LTE_4) [ "$scenario" != missing ] || return 1; echo child ;;
            *) return 1 ;;
        esac
    }
    jsonfilter() {
        if [ -s "$tmp/actions" ] && [ "$scenario" != permanent ]; then scenario=healthy; fi
        read -r obj
        case "$2" in
            @.up) if [[ "$scenario" = unavailable || "$scenario" = pending ]]; then echo false; elif [ "$obj" = child ] && [[ "$scenario" = late_lease || "$scenario" = child_down || "$scenario" = delayed ]]; then echo false; else echo true; fi ;;
            @.l3_device) if [ "$obj" = child ] && [ "$scenario" = wrong ]; then echo usb1; else echo usb0; fi ;;
            @.available) if [[ "$scenario" = unavailable || "$scenario" = pending ]]; then echo false; else echo true; fi ;;
            @.autostart) if [ "$scenario" = disabled ]; then echo false; else echo true; fi ;;
            @.pending) if [ "$scenario" = pending ]; then echo true; else echo false; fi ;;
            *ipv4-address*) [ "$scenario" != noaddr ] || return 1; echo 10.0.0.2 ;;
            *) return 1 ;;
        esac
    }
    result=0
    ( . "$tmp/data.sh" ) || result=$?
    case "$scenario" in
        pending|locked|disabled) [ ! -s "$tmp/actions" ] ;;
        permanent) [ "$result" -ne 0 ] && [ "$(grep -c '^up LTE$' "$tmp/actions")" -eq 3 ] ;;
        *) [ "$result" -eq 0 ] || return 1
           case "$scenario" in
               unregistered) [ "$(cat "$tmp/tick")" = 9 ] || return 1 ;;
               late_lease) [ "$(cat "$tmp/tick")" = 8 ] || return 1 ;;
               unavailable) [ "$(cat "$tmp/tick")" = 3 ] && [ "$(cat "$tmp/available")" = "LTE 1" ] || return 1 ;;
               carrier|stale) [ "$(cat "$tmp/tick")" = 3 ] && [ "$(head -3 "$tmp/waits")" = $'3\n3\n3' ] || return 1 ;;
               missing|child_down) [ "$(cat "$tmp/tick")" = 6 ] || return 1 ;;
           esac
           case "$scenario" in
               healthy|delayed) [ ! -s "$tmp/actions" ] ;;
               *) [ "$(cat "$tmp/actions")" = $'down LTE\nup LTE' ] ;;
           esac ;;
    esac
)
for data_test in unavailable pending unregistered late_lease stale healthy delayed child_down missing carrier wrong noaddr disabled permanent locked; do
    data_case "$data_test" || { echo "Data recovery failed: $data_test" >&2; exit 1; }
done

# Band changes: simulate the modem with a scenario-driven sms_tool and a no-wait flock/sleep.
cat > "$tmp/bin/flock" <<'EOF'
#!/bin/sh
shift 2
exec "$@"
EOF
cat > "$tmp/bin/sleep" <<'EOF'
#!/bin/sh
exit 0
EOF
cat > "$tmp/bin/sms_tool" <<'EOF'
#!/bin/sh
# Invoked as: sms_tool -d <port> at <command>
cmd="$4"
echo "$cmd" >> "$TEST_DIR/sms-calls"
case "$cmd" in
    AT+SPLBAND=0)
        case "$SMS_SCENARIO" in
            reverting|phase39_revert)
                if [ "$(grep -c '^AT+SPLBAND=0$' "$TEST_DIR/sms-calls")" -eq 1 ]; then
                    echo '+SPLBAND: 0,0,0,132,0'
                else
                    echo '+SPLBAND: 0,128,0,132,0'
                fi ;;
            settling)
                if [ "$(grep -c '^AT+SPLBAND=0$' "$TEST_DIR/sms-calls")" -eq 1 ]; then
                    echo '+SPLBAND: 0,0,0,0,0'
                else
                    echo '+SPLBAND: 0,0,0,132,0'
                fi ;;
            defaults) echo '+SPLBAND: 0,128,0,132,0' ;;
            custom) echo '+SPLBAND: 0,128,0,4,0' ;;
            zero) echo '+SPLBAND: 0,0,0,0,0' ;;
            *) echo '+SPLBAND: 0,0,0,132,0' ;;
        esac
        [ "$SMS_SCENARIO" != query_fails ] || exit 1
        echo OK
        ;;
    AT+SPLBAND=1,*)
        [ "$SMS_SCENARIO" != band_fails ] || exit 1
        ;;
    'AT+CFUN?')
        case "$SMS_SCENARIO" in
            phase39*)
                count="$(grep -c '^AT+CFUN?$' "$TEST_DIR/sms-calls")"
                case "$count" in
                    1) echo '+CFUN: 0' ;;
                    2|3) echo '+CME ERROR: 4'; exit 1 ;;
                    *)
                        case "$SMS_SCENARIO" in
                            phase39_off) echo '+CFUN: 0' ;;
                            phase39_error) printf '+CFUN: 1\r\n+CME ERROR: 4\r\n' ;;
                            phase39_conflict) printf '+CFUN: 1\r\n+CFUN: 0\r\n' ;;
                            phase39_partial) echo '+CFUN: 1'; exit 1 ;;
                            phase39_none) echo OK ;;
                            *) echo '+CFUN: 1' ;;
                        esac ;;
                esac ;;
            phase36a)
                case "$(grep -c '^AT+CFUN=1$' "$TEST_DIR/sms-calls" || :)" in
                    0) echo OK ;;
                    1) echo '+CFUN: 0' ;;
                    *) echo '+CFUN: 1' ;;
                esac ;;
            phase36b|phase36c)
                if [ "$(grep -c '^AT+CFUN=1$' "$TEST_DIR/sms-calls")" -lt 3 ]; then
                    echo '+CME ERROR: 4'; exit 1
                fi
                echo '+CFUN: 1' ;;
            observed_cycle|off_only)
                if [ "$SMS_SCENARIO" = observed_cycle ] && grep -qx 'AT+CFUN=1' "$TEST_DIR/sms-calls"; then
                    echo '+CFUN: 1'
                else
                    echo '+CFUN: 0'
                fi ;;
            conflicting) printf '+CFUN: 0\r\n+CFUN: 1\r\n' ;;
            cold34) echo '+CME ERROR: 4'; exit 1 ;;
            ack_lost|cfun0_fails) printf '+CFUN: 1\r\nOK\r\n' ;;
            cfun1_never) echo '+CFUN: 0' ;;
            *) echo '+CFUN: 1'; exit 1 ;;
        esac
        ;;
    AT+CFUN=0)
        case "$SMS_SCENARIO" in phase36a|phase39*) exit 2 ;; observed_cycle|off_only|conflicting|cfun0_fails|both_fail) exit 1 ;; esac
        ;;
    AT+CFUN=1)
        attempts="$(grep -c '^AT+CFUN=1$' "$TEST_DIR/sms-calls")"
        case "$SMS_SCENARIO" in
            cold34) [ "$attempts" -ge 3 ] || { echo '+CME ERROR: 4'; exit 1; } ;;
            phase36a|phase36b) [ "$attempts" -ge 2 ] || { echo '+CME ERROR: 4'; exit 1; } ;;
            phase36c) echo '+CME ERROR: 4'; exit 1 ;;
            cfun1_retry) [ "$attempts" -ge 3 ] || exit 1 ;;
            ack_lost|cfun1_never|both_fail) exit 1 ;;
        esac
        ;;
esac
exit 0
EOF
chmod +x "$tmp/bin/flock" "$tmp/bin/sleep" "$tmp/bin/sms_tool"

run_setbands() (
    export SMS_SCENARIO="$1"
    export PATH="$tmp/bin:$PATH"
    export MODEMBAND_NO_SAVE="${3:-1}"
    rm -f -- "$tmp/sms-calls" "$tmp/log" "$tmp/uci-calls"
    : > "$tmp/sms-calls"
    # shellcheck disable=SC1091
    . "$tmp/lib.sh"
    lt72a_detect_at_port() { echo /dev/null; }
    logger() { echo "$*" >> "$tmp/log"; }
    uci() {
        echo "$*" >> "$tmp/uci-calls"
        case "$1" in
            -q) echo '3 8 40' ;;
            set) [ "$SMS_SCENARIO" != save_fails ] ;;
            commit) [ "$SMS_SCENARIO" != commit_fails ] ;;
            *) return 1 ;;
        esac
    }
    sleep() { :; }
    # shellcheck disable=SC1091
    . "$tmp/handler.sh"
    result=0
    setbands "${2:-3 8}" || result=$?
    echo "$result"
)
cfun_calls() { grep -c "^AT+CFUN=$1\$" "$tmp/sms-calls" || true; }

# 1. Everything works: radio is cycled once and the band selection verifies.
[ "$(run_setbands ok)" -eq 0 ] || { echo 'setbands failed in the normal case' >&2; exit 1; }
[ "$(cfun_calls 0)" -eq 1 ] && [ "$(cfun_calls 1)" -eq 1 ] || { echo 'Unexpected radio cycle count' >&2; exit 1; }

[ "$(run_setbands settling)" -eq 0 ]
[ "$(grep -c '^AT+SPLBAND=1,' "$tmp/sms-calls")" -eq 1 ]
[ "$(cfun_calls 0)" -eq 1 ] && [ "$(cfun_calls 1)" -eq 1 ]
[ "$(grep -c '^AT+SPLBAND=0$' "$tmp/sms-calls")" -eq 3 ]

# 2. A failed band command must not be followed by a modem reset.
[ "$(run_setbands band_fails)" -ne 0 ] || { echo 'Failed band command accepted' >&2; exit 1; }
[ "$(wc -l < "$tmp/sms-calls" | tr -d ' ')" -eq 1 ]
if grep -q 'CFUN' "$tmp/sms-calls"; then
    echo 'Modem reset followed a failed band command' >&2
    exit 1
fi

# RC23 cycle 1: only accept a lost disable acknowledgement if the
# transition and requested mask were both observed. Never repeat CFUN=0.
[ "$(run_setbands observed_cycle)" -eq 0 ]
[ "$(cfun_calls 0)" -eq 1 ] && [ "$(cfun_calls 1)" -eq 1 ] || exit 1
grep -qF "OFF and ON confirmed by readback" "$tmp/log"
[ "$(run_setbands observed_cycle '3 8 40')" -ne 0 ]
for broken in off_only conflicting; do
    [ "$(run_setbands "$broken")" -ne 0 ]
    [ "$(cfun_calls 0)" -eq 1 ] && [ "$(cfun_calls 1)" -ge 1 ] || exit 1
done

# Acknowledged OFF, missing ON acknowledgement, two live ON reads and stable mask.
[ "$(run_setbands ack_lost)" -eq 0 ]
[ "$(cfun_calls 1)" -eq 1 ] && [ ! -e "$tmp/uci-calls" ] || exit 1
[ "$(grep -c '^AT+CFUN?$' "$tmp/sms-calls")" -eq 2 ]
[ "$(run_setbands cold34)" -eq 0 ]
[ "$(cfun_calls 1)" -eq 3 ] && [ "$(cfun_calls 0)" -eq 1 ] || exit 1
[ "$(run_setbands reverting '3 8' 0)" -ne 0 ]
[ ! -e "$tmp/uci-calls" ]

# Phase 36: late OFF, transient error, and three rejected enables.
for trace in phase36a phase36b phase36c; do
    [ "$(run_setbands "$trace")" -eq 0 ] || exit 1
    [ "$(cfun_calls 0)" -eq 1 ] || exit 1
    case "$trace" in
        phase36a) grep -qF 'OFF and ON confirmed' "$tmp/log" || exit 1 ;;
        phase36c) grep -qF 'radio ON twice' "$tmp/log" || exit 1 ;;
    esac
    if [ "$trace" = phase36c ]; then expected=3; else expected=2; fi
    [ "$(cfun_calls 1)" -eq "$expected" ] || exit 1
done

# RC26 cold boot 2: timeout, OFF, enable OK, two CME 4 replies, late ON.
[ "$(run_setbands phase39 '3 8' 0)" -eq 0 ]
grep -qF 'Delayed ON verified' "$tmp/log"
grep -qF 'commit modemband' "$tmp/uci-calls"
[ "$(cfun_calls 0)" -eq 1 ] && [ "$(cfun_calls 1)" -eq 1 ] || exit 1
[ "$(grep -c '^AT+CFUN?$' "$tmp/sms-calls")" -eq 4 ]
[ "$(grep -c '^AT+SPLBAND=0$' "$tmp/sms-calls")" -eq 2 ]
for broken in phase39_off phase39_none phase39_error phase39_conflict phase39_partial phase39_revert; do
    [ "$(run_setbands "$broken" '3 8' 0)" -ne 0 ] || exit 1
    [ ! -e "$tmp/uci-calls" ] || exit 1
    [ "$(cfun_calls 0)" -eq 1 ] && [ "$(cfun_calls 1)" -eq 1 ] || exit 1
    [ "$(grep -c '^AT+SPLBAND=1,' "$tmp/sms-calls")" -eq 1 ] || exit 1
    if [ "$broken" != phase39_revert ]; then
        grep -qF 'ON verification timed out' "$tmp/log" || exit 1
        [ "$(grep -c '^AT+CFUN?$' "$tmp/sms-calls")" -eq 6 ] || exit 1
    fi
    if grep -qF 'Command error: AT+CFUN=0' "$tmp/log"; then exit 1; fi
done

# 3. A transient AT+CFUN=1 failure is retried until the radio is back on.
[ "$(run_setbands cfun1_retry)" -eq 0 ] || { echo 'Transient AT+CFUN=1 failure was not recovered' >&2; exit 1; }
[ "$(cfun_calls 1)" -eq 3 ] || { echo 'AT+CFUN=1 was not retried' >&2; exit 1; }

# 4. If the radio can never be switched back on, keep trying, then report failure loudly.
[ "$(run_setbands cfun1_never)" -ne 0 ] || { echo 'Permanent AT+CFUN=1 failure reported as success' >&2; exit 1; }
[ "$(cfun_calls 1)" -eq 3 ] || { echo 'AT+CFUN=1 retries not exhausted' >&2; exit 1; }
grep -qF 'AT+CFUN=1 after 3 attempts. Radio readback: off' "$tmp/log"
[ "$(run_setbands both_fail '3 8' 0)" -ne 0 ]
[ "$(grep -c '^AT+CFUN?$' "$tmp/sms-calls")" -ge 3 ] || exit 1
grep -qF 'AT+CFUN=0 and AT+CFUN=1 after 3 restart attempts. Radio readback: unknown' "$tmp/log"
[ "$(cfun_calls 1)" -eq 3 ] && [ ! -e "$tmp/uci-calls" ] || exit 1

# A failed command with plausible partial output cannot verify a change.
[ "$(run_setbands query_fails)" -ne 0 ] || { echo 'Failed band readback accepted' >&2; exit 1; }
[ "$(run_setbands zero)" -ne 0 ] || { echo 'All-zero readback accepted' >&2; exit 1; }
[ "$(run_setbands defaults '3 8 40')" -eq 0 ]
grep -qxF 'AT+SPLBAND=1,0,128,0,132,0' "$tmp/sms-calls"
[ "$(run_setbands custom '3 40')" -eq 0 ]
grep -qxF 'AT+SPLBAND=1,0,128,0,4,0' "$tmp/sms-calls"
[ ! -e "$tmp/uci-calls" ]
[ "$(run_setbands custom '3 40' 0)" -eq 0 ]
grep -qxF 'set modemband.@modemband[0].saved_bands=3 40' "$tmp/uci-calls"
grep -qxF 'commit modemband' "$tmp/uci-calls"
[ "$(run_setbands defaults '3 8 40' 0)" -eq 0 ]
[ "$(wc -l < "$tmp/uci-calls")" -eq 1 ]
for failure in save_fails commit_fails; do
    [ "$(run_setbands "$failure" '3 8' 0)" -ne 0 ]
    grep -q 'saving to UCI failed' "$tmp/log"
done
[ "$(run_setbands invalid '0')" -ne 0 ] && [ ! -s "$tmp/sms-calls" ] || {
    echo 'Invalid selection reached the modem' >&2; exit 1;
}

# 5. If switching the radio off fails, it is still switched (back) on and the failure is reported.
[ "$(run_setbands cfun0_fails)" -ne 0 ] || { echo 'Failed AT+CFUN=0 reported as success' >&2; exit 1; }
[ "$(cfun_calls 1)" -ge 1 ] || { echo 'AT+CFUN=1 skipped after a failed AT+CFUN=0' >&2; exit 1; }
grep -qF 'AT+CFUN=0. Radio readback: on. Band change unverified.' "$tmp/log"

# AT port discovery must never choose the NCM control port (interface :1.8).
# The library is run against a fake sysfs/dev tree; "-c" (character device) becomes "-e".
fake="$tmp/fake"
sed -e "s|/sys/bus/usb/devices|$fake/sys/bus/usb/devices|g" \
    -e "s|/dev/|$fake/dev/|g" \
    -e 's|\[ -c "\$dev" \]|[ -e "$dev" ]|g' \
    "$root/files/usr/lib/lt72a-modem.sh" > "$tmp/detect-lib.sh"
grep -q "$fake/dev/" "$tmp/detect-lib.sh" && grep -q "$fake/sys/bus/usb/devices" "$tmp/detect-lib.sh" \
    || { echo 'Fake-sysfs rewrite of the library did not apply' >&2; exit 1; }

make_port() { # <interface suffix> <tty name>
    mkdir -p "$fake/sys/bus/usb/devices/1-1/1-1:$1/$2"
    : > "$fake/dev/$2"
}
detect() ( # <preferred suffix>; prints the detected port relative to the fake tree, or NONE
    uci() { echo "$fake/dev/lt72a-ncm"; }
    # shellcheck disable=SC1090
    . "$tmp/detect-lib.sh"
    port="$(lt72a_detect_at_port "$1")" || { echo NONE; exit 0; }
    echo "${port#"$fake"/dev/}"
)
reset_fake() {
    rm -rf -- "$fake"
    mkdir -p "$fake/sys/bus/usb/devices/1-1" "$fake/dev"
    echo 1782 > "$fake/sys/bus/usb/devices/1-1/idVendor"
    echo 4055 > "$fake/sys/bus/usb/devices/1-1/idProduct"
}

reset_fake
make_port 1.8 ttyUSB3; make_port 1.11 ttyUSB5; make_port 1.13 ttyUSB6
ln -s "$fake/dev/ttyUSB3" "$fake/dev/lt72a-ncm"
[ "$(detect 1.11)" = ttyUSB5 ] || { echo 'Preferred AT port (:1.11) not selected' >&2; exit 1; }
[ "$(detect 1.13)" = ttyUSB6 ] || { echo 'Preferred AT port (:1.13) not selected' >&2; exit 1; }

# Only the NCM control port exists: refuse instead of talking AT to it.
reset_fake
make_port 1.8 ttyUSB3
ln -s "$fake/dev/ttyUSB3" "$fake/dev/lt72a-ncm"
[ "$(detect 1.11)" = NONE ] || { echo 'NCM control port was offered as an AT port' >&2; exit 1; }

# Same, when the UCI device is not (yet) a symlink to the control port.
rm -f "$fake/dev/lt72a-ncm"
[ "$(detect 1.11)" = NONE ] || { echo 'NCM control port (:1.8) was offered without symlink' >&2; exit 1; }

# Fallback may use another serial interface, but still never :1.8.
make_port 1.9 ttyUSB4
[ "$(detect 1.11)" = ttyUSB4 ] || { echo 'Fallback AT port not selected' >&2; exit 1; }

echo 'Modem safety tests passed.'
