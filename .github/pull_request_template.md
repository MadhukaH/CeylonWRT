## Summary

Describe the change, why it is needed, and which phase or component it addresses.

## Verification Checklist

- [ ] Strictly Unix LF (`\n`) line endings and UTF-8 without BOM.
- [ ] `bash tests/static-qa.sh` passed locally.
- [ ] Router runtime scripts (`files/`) are BusyBox `ash` compatible (`sh -n` clean).
- [ ] Build automation scripts (`scripts/`) pass `bash -n` and ShellCheck.
- [ ] No passwords, tokens, keys, IMEI/IMSI/ICCID, MAC addresses, personal paths, or private backups included.
- [ ] Does not modify read-only partitions (`mtd0`–`mtd3`) or add excluded Home LTE Edition bloat.
- [ ] Upstream copyright notices and licenses preserved (`THIRD_PARTY_LICENSES.md` updated if needed).

## Test Status (Be Honest)

- Static QA: `PASS` / `FAIL` / `NOT TESTED`
- Cloud Firmware Build: `PASS` / `FAIL` / `NOT TESTED`
- Physical Router Hardware Test: `PASS` / `FAIL` / `NOT TESTED`
