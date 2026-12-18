#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Exercise restore decisions with simulated modem responses.
set -euo pipefail
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
tmp="$(mktemp -d)"
trap 'rm -rf -- "$tmp"' EXIT
export TEST_DIR="$tmp"
mkdir -p "$tmp/bin"

sed -e 's|/usr/lib/lt72a-modem.sh|/dev/null|' \
    -e "s|/usr/bin/modemband.sh|$tmp/bin/modemband.sh|g" \
    "$root/files/usr/sbin/modemband-restore" |
    sed '/# Prevent concurrent execution/,$d' > "$tmp/restore.sh"

cat > "$tmp/bin/modemband.sh" <<'EOF'
#!/bin/sh
echo "$1" >> "$TEST_DIR/calls"
case "$1" in
    getbands)
        [ "$SCENARIO" != query_failed ] || exit 1
        [ "$SCENARIO" != invalid ] || { echo ERROR; exit 0; }
        if [ "$SCENARIO" = match ] || [ -f "$TEST_DIR/applied" ]; then
            echo '3 8 40'
        else
            echo '3 8'
        fi
        ;;
    setbands)
        [ "$SCENARIO" != apply_failed ] || exit 1
        touch "$TEST_DIR/applied"
        ;;
    *) exit 1 ;;
esac
EOF
chmod +x "$tmp/bin/modemband.sh"

run_case() (
    SCENARIO="$1"
    export SCENARIO
    rm -f -- "$tmp/calls" "$tmp/applied"
    lt72a_detect_at_port() { echo /dev/null; }
    lt72a_at() { [ "$SCENARIO" != not_ready ]; }
    uci() { echo '3 8 40'; }
    logger() { :; }
    sleep() { :; }
    # shellcheck disable=SC1091
    source "$tmp/restore.sh"
    result=0
    run_restore || result=$?
    case "$SCENARIO" in
        not_ready) [ ! -e "$tmp/calls" ] && [ "$result" -eq 0 ] ;;
        query_failed|invalid)
            [ "$result" -ne 0 ] && ! grep -q setbands "$tmp/calls" ;;
        apply_failed)
            [ "$result" -ne 0 ] && [ "$(grep -c setbands "$tmp/calls")" -eq 1 ] ;;
        match) [ "$result" -eq 0 ] && ! grep -q setbands "$tmp/calls" ;;
        mismatch) [ "$result" -eq 0 ] && grep -q setbands "$tmp/calls" ;;
    esac
)
for scenario in not_ready query_failed invalid apply_failed match mismatch; do
    run_case "$scenario" || { echo "Restore test failed: $scenario" >&2; exit 1; }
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
        echo '+SPLBAND: 0,0,0,132,0'
        echo OK
        ;;
    AT+SPLBAND=1,*)
        [ "$SMS_SCENARIO" != band_fails ] || exit 1
        ;;
    AT+CFUN=0)
        [ "$SMS_SCENARIO" != cfun0_fails ] || exit 1
        ;;
    AT+CFUN=1)
        attempts="$(grep -c '^AT+CFUN=1$' "$TEST_DIR/sms-calls")"
        case "$SMS_SCENARIO" in
            cfun1_retry) [ "$attempts" -ge 3 ] || exit 1 ;;
            cfun1_never) exit 1 ;;
        esac
        ;;
esac
exit 0
EOF
chmod +x "$tmp/bin/flock" "$tmp/bin/sleep" "$tmp/bin/sms_tool"
sed 's|/usr/lib/lt72a-modem.sh|/dev/null|' "$root/files/usr/share/modemband/17824055" > "$tmp/handler.sh"

run_setbands() (
    export SMS_SCENARIO="$1"
    export PATH="$tmp/bin:$PATH"
    export MODEMBAND_NO_SAVE=1
    rm -f -- "$tmp/sms-calls" "$tmp/log"
    : > "$tmp/sms-calls"
    # shellcheck disable=SC1091
    . "$root/files/usr/lib/lt72a-modem.sh"
    lt72a_detect_at_port() { echo /dev/null; }
    logger() { echo "$*" >> "$tmp/log"; }
    sleep() { :; }
    # shellcheck disable=SC1091
    . "$tmp/handler.sh"
    result=0
    setbands '3 8' || result=$?
    echo "$result"
)
cfun_calls() { grep -c "^AT+CFUN=$1\$" "$tmp/sms-calls" || true; }

# 1. Everything works: radio is cycled once and the band selection verifies.
[ "$(run_setbands ok)" -eq 0 ] || { echo 'setbands failed in the normal case' >&2; exit 1; }
[ "$(cfun_calls 0)" -eq 1 ] && [ "$(cfun_calls 1)" -eq 1 ] || { echo 'Unexpected radio cycle count' >&2; exit 1; }

# 2. A failed band command must not be followed by a modem reset.
[ "$(run_setbands band_fails)" -ne 0 ] || { echo 'Failed band command accepted' >&2; exit 1; }
[ "$(wc -l < "$tmp/sms-calls" | tr -d ' ')" -eq 1 ]
if grep -q 'CFUN' "$tmp/sms-calls"; then
    echo 'Modem reset followed a failed band command' >&2
    exit 1
fi

# 3. A transient AT+CFUN=1 failure is retried until the radio is back on.
[ "$(run_setbands cfun1_retry)" -eq 0 ] || { echo 'Transient AT+CFUN=1 failure was not recovered' >&2; exit 1; }
[ "$(cfun_calls 1)" -eq 3 ] || { echo 'AT+CFUN=1 was not retried' >&2; exit 1; }

# 4. If the radio can never be switched back on, keep trying, then report failure loudly.
[ "$(run_setbands cfun1_never)" -ne 0 ] || { echo 'Permanent AT+CFUN=1 failure reported as success' >&2; exit 1; }
[ "$(cfun_calls 1)" -eq 3 ] || { echo 'AT+CFUN=1 retries not exhausted' >&2; exit 1; }
grep -q 'AT+CFUN' "$tmp/log" || { echo 'Radio cycle failure was not logged' >&2; exit 1; }

# 5. If switching the radio off fails, it is still switched (back) on and the failure is reported.
[ "$(run_setbands cfun0_fails)" -ne 0 ] || { echo 'Failed AT+CFUN=0 reported as success' >&2; exit 1; }
[ "$(cfun_calls 1)" -ge 1 ] || { echo 'AT+CFUN=1 skipped after a failed AT+CFUN=0' >&2; exit 1; }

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
