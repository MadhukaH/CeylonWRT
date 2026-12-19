# CeylonWRT hardware acceptance checklist

> **Status: no step in this document has been run on a physical router yet.** Every result is open. `v1.0.0-rc14` is a Pre-release because this checklist has not been completed (see [ENGINEERING_HANDOVER.md](ENGINEERING_HANDOVER.md), sections 8 to 10).

This checklist turns the open hardware items of the release review into steps that can be run, recorded and repeated. Together with the read-only report script [`scripts/router-acceptance-check.sh`](../scripts/router-acceptance-check.sh) it answers one question: *does an image behave on a real TOZED ZLT S12 PRO with an LT72-A modem the way the build and the tests say it does?*

## 1. Ground rules

- **This document authorizes nothing.** Each router task (connecting, backing up, flashing, rebooting, resetting, changing a setting) needs the maintainer's explicit authorization for that task. Do not assume the installed firmware version; read it (phase 0).
- Steps marked **⚠** change the router, the modem or the network. Everything else only reads.
- Whoever runs the commands needs a computer on the router's LAN. A cloud-hosted agent session cannot reach `192.168.2.1`.
- The maintainer's safety rules apply to every phase:
  - Before any flash: verify the exact hardware identity, verify the SSH host key independently, create a secure backup, verify the firmware checksum, run `sysupgrade -T`, keep a recovery route, and state whether settings are retained.
  - Never force-flash (`-F`). Never modify the bootloader or the factory calibration partitions. Never touch IMEI, SIM identity or modem calibration.
  - Remove only the temporary access keys created for the task, and only after verification.
  - Never publish passwords, private keys or router backups. Keep backups and raw reports outside the repository.
- A `PASS` line only says that a value matched what the image is built to produce. LEDs, Wi-Fi association, real throughput and behaviour over time still need a person.

## 2. What you need

- The router, its power supply and an Ethernet cable to a LAN port; a computer with `ssh`, `scp`, `ssh-keygen`, `ssh-keyscan` and `sha256sum`. On Windows use Git Bash.
- The image and `SHA256SUMS` of the release being tested, and a second device for Wi-Fi tests.
- An active SIM and, if your carrier needs one, its APN. A flash with `-n` forgets every setting, including the APN.
- A private folder outside the repository for the backup and the reports.
- A recovery route you have read before starting: [RECOVERY.md](../RECOVERY.md). Failsafe mode is documented there; the UART and TFTP route is **not tested** (phase 9 is how that changes).

## 3. The read-only report

```bash
ssh root@192.168.2.1 'sh -s' < scripts/router-acceptance-check.sh > report-01.txt
echo "exit status: $?"
grep -E '^(FAIL|WARN)' report-01.txt
```

On Windows PowerShell the `<` operator does not exist and piping text can change line endings, so use Git Bash or `cmd /c "ssh root@192.168.2.1 sh -s < scripts\router-acceptance-check.sh > report-01.txt"`.

| Option | Effect |
| --- | --- |
| `'CHECK_AT=0 sh -s'` | Skip the modem AT queries (no traffic to the modem at all). |
| `'CHECK_NET=1 sh -s'` | Also send one ping and one DNS lookup (uses a little LTE data). |

**What it does.** It reads UCI settings, `/etc`, `/rom`, sysfs, the process and socket lists, the `wan` firewall chain, the system log, and asks the modem four read-only questions (`AT+CFUN?`, `AT+CEREG?`, `AT+CSQ` and the band query `AT+SPLBAND=0` that `modemband` uses) through the project's `flock` helper. It writes no file other than the lock file in RAM and changes no setting, service, interface or modem state. `tests/router-check-test.sh` enforces this: the script text may contain no command that writes, no output redirection except to `/dev/null`, and no AT command beyond those four; it is also run against stub commands that record every call.

**What it never prints.** Wi-Fi passphrases (only length and whether the format is the factory format), password hashes, SSH keys, MAC addresses, modem and SIM identifiers, cell identifiers (quoted values and numbers of ten or more digits are masked in log lines) and the public IP address. It does print SSIDs, versions, LED names and filtered log lines. Read a report before you share it.

**Reading it.**

| Prefix | Meaning |
| --- | --- |
| `PASS` | The value matched. |
| `FAIL` | It did not match. Record it and stop to investigate; do not repair by hand during acceptance. |
| `WARN` | A person must decide (for example: modem still searching, an SSH key is installed, `CSQ=99`). |
| `INFO` | Context only. |
| `~` | Changes from run to run (time, signal, log lines). Drop these lines before comparing two reports. |

Exit status: `0` no `FAIL`, `1` at least one `FAIL`, `2` not an OpenWrt system. After you change settings on purpose, `FAIL` lines in the *Factory defaults* section are expected, because that section compares with what the image ships.

To compare two reports:

```bash
diff <(grep -v '^~' report-01.txt) <(grep -v '^~' report-02.txt)
```

You are piping a script into a root shell: run it from an unmodified checkout of this repository and read it first. A normal run takes a few seconds. If the modem does not answer it can take about a minute, because each AT command is bounded to 8 seconds and tried twice.

## 4. Phases

Record every result in the template in section 6. Save each report with a number and the phase.

### Phase 0 - Pre-flight (read-only, before touching the firmware)

- [ ] **Identity.** Read, do not assume:

  ```bash
  ssh root@<router-ip> 'cat /tmp/sysinfo/board_name; cat /etc/openwrt_release; cat /etc/techdisk-release 2>/dev/null; cat /proc/mtd'
  ```

  Expect board `tozed,zlt-s12-pro`. `/proc/mtd` must list `u-boot` (`00030000`), `u-boot-env` (`00008000`), `tozed-conf` (`00008000`), `factory` (`00010000`) and `firmware` (`00fb0000`), sizes in hexadecimal bytes as in [RECOVERY.md](../RECOVERY.md). Kernel and rootfs sub-partitions are normal. These names and sizes come from the device tree as summarized in RECOVERY.md and have not yet been compared with a real `/proc/mtd`. Any other board name or layout: **stop**, and correct this document once the cause is known.
- [ ] **SSH host key, verified independently.** From your computer:

  ```bash
  ssh-keyscan -t ed25519 <router-ip> 2>/dev/null | ssh-keygen -lf -
  ```

  Compare the `SHA256:` fingerprint with one obtained by a different path: the UART console (`dropbearkey -y -f /etc/dropbear/dropbear_ed25519_host_key`, which prints the public key and its fingerprint, never the private key) or a fingerprint you recorded earlier. If you have no independent path, **do not continue**; ask the maintainer. A direct cable lowers the risk of a man in the middle but does not replace the comparison.
- [ ] **Backup, stored privately** (it contains password hashes, Wi-Fi keys and SSH keys):

  ```bash
  ssh root@<router-ip> 'sysupgrade -b -' > ../private/pre-ceylonwrt-backup.tar.gz
  tar -tzf ../private/pre-ceylonwrt-backup.tar.gz | head
  sha256sum ../private/pre-ceylonwrt-backup.tar.gz
  ```

  Optional and read-only: a copy of the calibration partition, so that it could be restored if it were ever damaged. Check the name in `/proc/mtd` first; it holds the device's own MAC addresses and RF calibration, so keep it private and never flash it to another device.

  ```bash
  ssh root@<router-ip> 'cat /dev/mtd3ro' > ../private/factory-mtd3.bin
  ```
- [ ] **Carrier settings.** If the current firmware has an `LTE` interface, note its APN: `ssh root@<router-ip> 'uci -q get network.LTE.apn'`. Do not print the whole network configuration; it can hold a SIM PIN or password.
- [ ] **Image integrity.**

  ```bash
  sha256sum -c --ignore-missing SHA256SUMS
  ```

  Write the image SHA-256 in the record. Stop on any mismatch.
- [ ] **Upload (writes to RAM only) and test.** Use `scp -O` if `scp` complains about a missing `sftp-server`.

  ```bash
  scp -O CeylonWRT-<version>-S12-PRO-sysupgrade.bin root@<router-ip>:/tmp/
  ssh root@<router-ip> 'sha256sum /tmp/CeylonWRT-<version>-S12-PRO-sysupgrade.bin; sysupgrade -T /tmp/CeylonWRT-<version>-S12-PRO-sysupgrade.bin; echo "sysupgrade -T exit status: $?"'
  ```

  The router-side hash must equal the local one and the test must exit with `0`. Otherwise **stop**; never use `-F`.
- [ ] **Recovery route ready** (failsafe steps read; UART adapter at hand if possible).

### Phase 1 - Flash ⚠

State out loud before you start: **settings will not be retained**. `-n` discards every setting, password, key and Wi-Fi passphrase; the backup from phase 0 is the only way back. Use it when coming from non-CeylonWRT firmware, as [INSTALLATION.md](../INSTALLATION.md) recommends. Testing an upgrade that keeps settings is a separate test; record it as such.

- [ ] ⚠ `ssh root@<router-ip> 'sysupgrade -n /tmp/CeylonWRT-<version>-S12-PRO-sysupgrade.bin'`
- [ ] Do not remove power. The SSH connection drops; that is normal. Wait at least three minutes for the router to answer on `192.168.2.1`.
- [ ] The new image has new SSH host keys. Remove only the old entry for this address (`ssh-keygen -R 192.168.2.1`) and **repeat the host key comparison from phase 0**. SSH as `root` is only possible after phase 2 sets a password.

### Phase 2 - First boot (factory defaults)

- [ ] Browser: `https://192.168.2.1`. The certificate is self-signed, so a warning is expected; verify the device before accepting it (see [LOCAL-HTTPS.md](LOCAL-HTTPS.md) for a trusted certificate). The login page and the browser tab show CeylonWRT branding, and **System → About CeylonWRT** shows the image version.
- [ ] `curl -sI http://192.168.2.1/ | head -n 3` answers with a redirect to `https://`.
- [ ] ⚠ Set a strong root password in LuCI (**System → Administration**). No password is shipped. Store it in a password manager, never in the record.
- [ ] **Network → Wireless**: both `CeylonWRT_2.4G` and `CeylonWRT_5G` are enabled with WPA2-PSK (CCMP). Both use **one** random passphrase of 36 characters (a UUID), unique to this router. Connect a second device to each band with it and open a web page.
- [ ] Run the report and keep it as `report-02-first-boot.txt`. Expected: no `FAIL` in any section. A `WARN` about an authorized key means you added one; see phase 10.
- [ ] LEDs, by eye: power; LAN link; Wi-Fi LED on while an access point is up (it is driven by `wifi-led-monitor`); modem link LED and signal bars once LTE is up. The report lists the LED names it finds.
- [ ] Memory and storage headroom:

  ```bash
  ssh root@192.168.2.1 'free; df -h /overlay /tmp; uptime'
  ```

### Phase 3 - LTE

Insert the SIM with the router powered off.

- [ ] After three minutes, run the report with `CHECK_NET=1` (`'CHECK_NET=1 sh -s'`). Check for modem `1782:4055`, the `/dev/lt72a-ncm` link to the `:1.8` port, a separate AT port, `CFUN` level 1 and registration status 1 or 5. The `LTE` interface must be up. The IPv4 address can be on `LTE` itself or on its active DHCP child `LTE_4`. Check the default route, ping and DNS separately.
- [ ] **Modem → 3ginfo-lite** shows operator, signal and bands. From a LAN device, a real download works.
- [ ] **Modem → Preferred LTE Bands** shows all three defaults selected. For `B3 B8 B40` the saved value and the active list must both be `3 8 40` (mask `0,128,0,132,0`). Check the access technology separately. On the affected LT72-A, registration status 1 and a DHCP lease were both possible on EDGE (`AcT 3`). Look for LTE (`AcT 7`) and working data. Treat a missing or unknown technology as unconfirmed.
- [ ] ⚠ With wired management access, select a non-default set supported by the carrier (for example `B3` alone) and apply. After the radio restarts, verify that LTE reconnects, `CFUN` is 1 and the report shows the selected bands as both saved and active.
- [ ] ⚠ Keep that selection through a soft reboot and a cold boot. Three minutes after each boot, check the same saved and active bands, the LTE connection and the `modemband-restore` log. Record whether the mask already matched or the service restored it. Restore the original selection after the test.

- [ ] Signal LEDs follow the signal. If the report shows `CSQ 99`, the LED monitor falls back to RSRP; record what the LEDs show.

An all-zero `+SPLBAND: 0,0,0,0,0` response leaves the selection unconfirmed. The restore service checks an initial match again after five seconds and rechecks a zero mask after three seconds. On the zero-mask path it can apply a valid saved selection once per invocation. A failed query, malformed response or missing saved selection on this path must not trigger a write. Older handlers may report only that the active bands could not be read.

After a verified restore the service polls `AT+COPS?` up to four times, five seconds apart. If EDGE persists, record it as a failed LTE recovery even if the band selection was restored. The service keeps the data connection available and avoids further radio cycles. The band selection does not force an LTE-only network mode.

### Phase 4 - Soft reboots ⚠

Repeat three times: ⚠ `ssh root@192.168.2.1 reboot`, wait three minutes, run the report (`report-04-N.txt`).

- [ ] No `FAIL` in any run. `diff` of the reports (without `~` lines) shows only expected differences, such as `ttyUSB` numbers, which the kernel may assign in a different order; explain anything else.
- [ ] LTE is up again without intervention each time. Note the approximate time from power-on to a working connection.

### Phase 5 - Cold boots ⚠

With the default `B3 B8 B40` selection, perform three cold boots. ⚠ Disconnect power for at least ten seconds, reconnect, wait three minutes and run the report (`report-05-N.txt`). Record the active list, saved list, technology and data connectivity for each boot.

- [ ] Same expectations as phase 4. Also try one cold boot **without** the SIM (power off first). That run is expected to report LTE problems (`FAIL` for the interface and address, `WARN` for registration); what matters is that nothing else breaks, the Wi-Fi and LuCI still work, and the system log lines show `modem-watchdog` reporting an absent SIM.

### Phase 6 - Modem re-enumeration (optional; needs separate explicit authorization) ⚠

`modem-watchdog` runs once at boot (see the defect table in [ENGINEERING_HANDOVER.md](ENGINEERING_HANDOVER.md)). This phase finds out what happens when the modem leaves and re-enters the USB bus while the router is running. It is the only phase that deliberately does that. A power cycle recovers the router from any outcome.

- [ ] Read-only: find the modem's USB device, and confirm the vendor and product IDs before touching anything.

  ```bash
  ssh root@192.168.2.1 'for d in /sys/bus/usb/devices/*; do [ -f "$d/idVendor" ] && echo "${d##*/} $(cat "$d/idVendor"):$(cat "$d/idProduct")"; done'
  ```
- [ ] ⚠ For the one device that shows `1782:4055` (never a hub or any other device). This is a soft re-enumeration: the driver is unbound and bound again, the modem is not power-cycled.

  ```bash
  ssh root@192.168.2.1 'echo 0 > /sys/bus/usb/devices/<device>/authorized; sleep 5; echo 1 > /sys/bus/usb/devices/<device>/authorized'
  ```
- [ ] After two minutes run the report. Record what happened to `/dev/lt72a-ncm`, the saved bands, the `LTE` interface and the LEDs. If LTE stays down until a power cycle, record that: it is the known limitation and the reason for the open defect.

### Phase 7 - Factory reset and backup restore ⚠

- [ ] Make a visible change (for example a different Wi-Fi SSID). ⚠ Reset with `ssh root@192.168.2.1 'firstboot -y && reboot'`. After three minutes the router is back at the defaults: SSID `CeylonWRT_*`, root password unset, **a new Wi-Fi passphrase** (compare by connecting; do not write the key down), new SSH host keys (remove the old entry and compare the fingerprint again) and a new HTTPS certificate. Run the report; no `FAIL`.
- [ ] Repeat with the **hardware reset button**: hold it for about ten seconds while the router runs ([RECOVERY.md](../RECOVERY.md), tier 2). Same expectations.
- [ ] Backup and restore. Set the root password again and change a harmless setting, create a backup (`sysupgrade -b -` as in phase 0), reset, then ⚠ restore: `scp -O backup.tar.gz root@192.168.2.1:/tmp/` and `ssh root@192.168.2.1 'sysupgrade -r /tmp/backup.tar.gz && reboot'`. The setting and the saved bands come back and the report has no `FAIL`.

### Phase 8 - Security and exposure

- [ ] The report's *Services and exposure* section: no `telnetd`, nothing on port 23, no accept rule for ports 22, 23, 80, 443 or 7681 in the `wan` input chain, `dropbear` bound to the LAN interface.
- [ ] From a LAN computer, only the expected ports answer. With `nmap` installed: `nmap -sT -p 1-1024,7681 192.168.2.1`. Expected open: 22, 53, 80, 443, 7681. Port 23 closed. Port 7681 is the web terminal over plain HTTP on the LAN (an open item); record it, do not hide it.
- [ ] SSH password login works only after the root password is set. No default password exists.
- [ ] If the SIM has a routable public address, test from outside the LAN that ports 22, 80, 443 and 7681 do not answer. Many carriers use CGNAT; then the firewall rule check above is the evidence, and the record should say so.
- [ ] Certificate details for the record: `openssl s_client -connect 192.168.2.1:443 </dev/null 2>/dev/null | openssl x509 -noout -subject -dates`.

### Phase 9 - UART and TFTP recovery rehearsal (optional; needs separate approval) ⚠

[RECOVERY.md](../RECOVERY.md) says this route is **not tested**. Do it only on a spare unit or with the maintainer's explicit approval, because it needs the case opened. Use a 3.3 V adapter, `115200 8N1`, TX, RX and GND only (never VCC). Record the exact boot messages, the key sequence and TFTP settings that worked, and then update RECOVERY.md. The recovery image must be the official OpenWrt initramfs for this board; verify its checksum first.

### Phase 10 - Wrap-up

- [ ] Remove **only** the temporary access keys created for this task (**System → Administration → SSH-Keys**), after the verification is finished. Confirm with a last report: no `WARN` about authorized keys.
- [ ] Keep the backup and reports outside the repository and out of issues and chat. Share only reviewed excerpts.
- [ ] Fill in section 6 and attach it to the release review of the candidate that was tested.

## 5. Proposed acceptance criteria

These are a proposal for the maintainer to adopt or change; they are not a decision.

- Phases 0 to 5 and 7 and 8 completed on the exact image that would become the release, with its SHA-256 in the record.
- No `FAIL` in any report from phases 2 to 5 and 7, apart from the deliberate no-SIM run; every `WARN` explained.
- Manual items done and noted: Wi-Fi on both bands, LTE data, band change and restore, LEDs, web interface branding, certificate behaviour.
- Phase 6 outcome documented (pass, or the limitation recorded and accepted).
- Software and button factory resets both return to the defaults with a new Wi-Fi passphrase.
- Anything not run is listed as not run, with the reason.

## 6. Result record (copy this block for each run)

```text
Image file:            CeylonWRT-<version>-S12-PRO-sysupgrade.bin
Image SHA-256:         <64 hex characters>
Release / commit:      <tag> / <commit>
Date and time:         <YYYY-MM-DD HH:MM (time zone)>
Tester:                <name>
Authorized by:         <name> for <task>
Router:                tozed,zlt-s12-pro  (serial or label: <your own note, no MAC addresses>)
Previous firmware:     <read in phase 0>
Settings retained:     no (sysupgrade -n)   |   yes (<why>)
Host key verified by:  <UART console | earlier record | not verified - stopped>
Backup stored at:      <private location; the hash is enough here>

Phase  Result (PASS / FAIL / NOT RUN)  Report file      Notes
0
1
2
3
4  (3 runs)
5  (3 runs)
6  (optional)
7
8
9  (optional)
10

Open problems:
Temporary keys removed:  <yes / none created>
```

Do not write passphrases, password hashes, SSH keys, ICCID, IMEI or MAC addresses in the record.
