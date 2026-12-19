# Recovery Guide

If LuCI still responds, export a backup before changing settings. For a Wi-Fi lockout, try wired LAN first. A factory reset erases custom settings, including saved bands. It does not revert the firmware version.

## Partition layout

In the official OpenWrt Device Tree for `tozed,zlt-s12-pro`, critical low-level partitions are marked **read-only**:

| Partition | Size | Access | Role |
|---|---:|---|---|
| `mtd0` (`u-boot`) | `192 KiB` | Read-Only | Bootloader (never modified) |
| `mtd1` (`u-boot-env`) | `32 KiB` | Read-Only | Bootloader environment |
| `mtd2` (`tozed-conf`) | `32 KiB` | Read-Only | OEM vendor configuration |
| `mtd3` (`factory`) | `64 KiB` | Read-Only | Wi-Fi 2.4G/5G RF EEPROMs & hardware MAC |
| `mtd4` (`firmware`) | `16,064 KiB` | Read-Write | OpenWrt / CeylonWRT `sysupgrade` container |

Standard `sysupgrade` writes exclusively to `mtd4` and never modifies `mtd0`–`mtd3` or internal LTE modem NVRAM/IMEI.

## Tier 1 — OpenWrt Failsafe Mode

The button timing and LED sequence still require hardware verification. Use Failsafe if a firewall rule, LAN IP change, or `/overlay` script locks you out:
1. Power off the router and connect a PC via Ethernet with static IP `192.168.1.2/24`.
2. Power on the router. When `yellow:power` / `blue:power` flashes rapidly during early boot, press the physical **Reset** button (`GPIO 13`).
3. Rapid flashing confirms Failsafe mode. Connect via `ssh root@192.168.1.1`.
4. Run `mount_root` to inspect/repair `/overlay`, or reset cleanly with `firstboot -y && reboot`.

## Tier 2 — Hardware Factory Reset

While booted normally, hold the physical **Reset** button for ~10 seconds until the LEDs signal reset. OpenWrt wipes `/overlay` and reboots cleanly into immutable `/rom` + `/etc/uci-defaults/99-techdisk-defaults`.
*(Note: the published `v1.0.0-rc14` image has not yet been factory-reset-tested on a physical router; that verification is pending Phase H hardware testing.)*

## Tier 3 — Serial UART + TFTP `initramfs` Recovery (`NOT TESTED`)

> **Honest Test Status:** Official OpenWrt `25.12.6` `initramfs-kernel.bin` (`7,673,212` bytes, SHA-256 `1161e45281648b4a03640b116cf722e0e93d608483e4be6d1b75b6ea528c84d3`) is verified available on `downloads.openwrt.org`. However, **physical UART console and TFTP recovery have NOT been physically tested on hardware by this project** (`NOT TESTED`). Availability of an `initramfs` file alone does not prove bootloader key sequences or TFTP environment variables on every unit.

General prerequisites if hardware recovery is ever needed:
- A **3.3V USB-to-TTL UART** adapter (`115200 8N1`, TX/RX/GND only — do NOT connect VCC).
- Access to the internal PCB UART header and a local TFTP server hosting `openwrt-25.12.6-ramips-mt7621-tozed_zlt-s12-pro-initramfs-kernel.bin`.
- Booting `initramfs-kernel.bin` into RAM allows running `sysupgrade -n` with a verified firmware image.

## Tier 4 — Returning to Stock OEM Firmware (`NOT TESTED`)

Returning to vendor OEM firmware requires a **per-device backup of your own router's stock firmware**. Never flash another router's `factory` (`mtd3`) or `tozed-conf` (`mtd2`) dump onto a different device, as doing so will corrupt Wi-Fi calibration and duplicate hardware MAC addresses.
