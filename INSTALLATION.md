# Installation Guide

> **Pre-Release Notice:** The newest published image is `v1.0.0-rc14`, a GitHub **Pre-release**. Its physical hardware acceptance (factory reset, cold boot, live LTE, LEDs, first-boot HTTPS) has not been completed and the UART/TFTP recovery path is untested (see [RECOVERY.md](RECOVERY.md)). Flash it only on a router you can recover, only after the checksum and `sysupgrade -T` checks below pass, and never with `-F`.

## Prerequisites

1. A verified **TOZED ZLT S12 PRO** (`tozed,zlt-s12-pro`) already running OpenWrt (`24.10.x` or `25.12.x`).
   - *Note:* Converting a brand-new router from vendor stock OEM firmware to OpenWrt requires initial bootloader/initramfs installation per official OpenWrt hardware documentation and is outside the scope of `sysupgrade`.
2. A wired **Ethernet connection** between your computer and any LAN port on the router.
3. A verified `CeylonWRT-v<version>-S12-PRO-sysupgrade.bin` image and matching `SHA256SUMS`.

## Step 1 — Verify Image Integrity

On Linux/macOS/Git Bash:
```bash
sha256sum -c SHA256SUMS
```
Do **not** proceed if the SHA-256 digest does not match exactly.

## Step 2 — Back Up Your Existing Configuration

Before upgrading, save a full configuration backup via LuCI (**System → Backup / Flash Firmware → Generate archive**) or SSH:
```bash
ssh root@<current-router-ip> "sysupgrade -b -" > pre-ceylonwrt-backup.tar.gz
```

Keep the archive off the router and check that it opens before proceeding. It may contain credentials. Use the LuCI download on Windows to avoid binary redirection issues.

## Step 3 — Verify Board Compatibility on Router

The commands below use RC14 as an example. Confirm the exact filename for your chosen build. Run `cat /tmp/sysinfo/board_name` and stop unless it prints `tozed,zlt-s12-pro`.

Upload the verified image to `/tmp/` on the router and run OpenWrt's non-destructive board check:
```bash
sysupgrade -T /tmp/CeylonWRT-v1.0.0-rc14-S12-PRO-sysupgrade.bin
```
If `sysupgrade -T` reports an error or board mismatch, **STOP immediately**. Never use `sysupgrade -F` (force flash).

## Step 4 — Clean Flash (Recommended When Migrating to CeylonWRT)

When migrating from stock OpenWrt or another OpenWrt-based build, perform a **clean flash without keeping legacy settings** (`sysupgrade -n`) so `/etc/uci-defaults/99-techdisk-defaults` initializes cleanly:
```bash
sysupgrade -n /tmp/CeylonWRT-v1.0.0-rc14-S12-PRO-sysupgrade.bin
```
Wait 2–3 minutes without unplugging power until `blue:power` turns solid and the Ethernet interface re-acquires a DHCP lease in `192.168.2.0/24`.

## Step 5 — Mandatory First-Boot Security Setup

1. Connect via trusted **Ethernet** and open `https://192.168.2.1` in your browser. The router generates a self-signed certificate on first boot. Verify the device identity before accepting a browser warning.

   For a device-specific certificate trusted by your Windows user account, see [Local HTTPS on Windows](docs/LOCAL-HTTPS.md).
2. **Set a strong administrator (root) password** immediately (no default password is shipped).
3. Both Wi-Fi APs start enabled with a device-local random WPA2 passphrase. Open **Network → Wireless**, edit each SSID to view or change its key, and store the key securely.
4. Insert your active LTE SIM card, verify `Modem → 3ginfo-lite` and `Modem → Preferred LTE Bands` (`B3`, `B8`, `B40`), and confirm internet connectivity.
