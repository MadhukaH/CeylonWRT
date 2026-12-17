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

# A failed band command must not be followed by a modem reset.
cat > "$tmp/bin/flock" <<'EOF'
#!/bin/sh
shift 2
exec "$@"
EOF
cat > "$tmp/bin/sms_tool" <<'EOF'
#!/bin/sh
echo "$*" >> "$TEST_DIR/sms-calls"
exit 1
EOF
chmod +x "$tmp/bin/flock" "$tmp/bin/sms_tool"
sed 's|/usr/lib/lt72a-modem.sh|/dev/null|' "$root/files/usr/share/modemband/17824055" > "$tmp/handler.sh"
(
    export PATH="$tmp/bin:$PATH"
    export LT72A_AT_LOCK="$tmp/at.lock"
    lt72a_detect_at_port() { echo /dev/null; }
    logger() { :; }
    # shellcheck disable=SC1091
    source "$tmp/handler.sh"
    if setbands '3 8' ; then echo 'Failed band command accepted' >&2; exit 1; fi
)
[ "$(wc -l < "$tmp/sms-calls" | tr -d ' ')" -eq 1 ]
if grep -q 'CFUN' "$tmp/sms-calls"; then
    echo 'Modem reset followed a failed band command' >&2
    exit 1
fi
echo 'Modem safety tests passed.'
