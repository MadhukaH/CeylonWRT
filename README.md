# CeylonWRT — Home LTE Edition

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="files/www/luci-static/techdisk/ceylonwrt-logo-on-dark.png">
  <img src="files/www/luci-static/techdisk/ceylonwrt-logo.png" width="260" alt="CeylonWRT">
</picture>

[![Validation](https://github.com/MadhukaH/CeylonWRT/actions/workflows/validate-project.yml/badge.svg)](https://github.com/MadhukaH/CeylonWRT/actions/workflows/validate-project.yml)
[![Security checks](https://github.com/MadhukaH/CeylonWRT/actions/workflows/security-check.yml/badge.svg)](https://github.com/MadhukaH/CeylonWRT/actions/workflows/security-check.yml)

[Install](INSTALLATION.md) · [Recover](RECOVERY.md) · [RC15 test results and open checks](docs/RC15_REVIEW.md) · [Changes](CHANGELOG.md)

> **Project Status: PRE-RELEASE — `v1.0.0-rc14` is published; a stable `v1.0.0` is not.**
> [`v1.0.0-rc14`](https://github.com/MadhukaH/CeylonWRT/releases/tag/v1.0.0-rc14) is a public GitHub **Pre-release** built from an evidence-reviewed commit. Physical hardware acceptance (factory reset, cold boot, live LTE, LEDs, first-boot HTTPS) has **not** been completed for it, so treat it as a test build. Verify `SHA256SUMS` and read [INSTALLATION.md](INSTALLATION.md) before flashing, and never flash unverified builds onto production routers. The path to a stable release is described in [docs/ENGINEERING_HANDOVER.md](docs/ENGINEERING_HANDOVER.md).

[සිංහල අනුවාදය (Sinhala README)](README_SI.md)

---

## Overview

**CeylonWRT – Home LTE Edition** is an independent, lightweight, open-source custom OpenWrt firmware project designed for reliable everyday household LTE internet on the **TOZED ZLT S12 PRO** router (`ramips/mt7621`).

Unlike runtime overlay setups that break after a factory reset, CeylonWRT embeds its web interface, LTE modem tooling, band-lock persistence, targeted cold-boot recovery, dual-band smart Wi-Fi LED monitor, LTE signal LED monitor, and lightweight RAM-only statistics directly into the immutable SquashFS (`/rom`) filesystem.

CeylonWRT is **100% independently buildable** from official OpenWrt and public open-source repositories — with **zero** DiluWRT authentication tokens, zero private repositories, zero telemetry, and zero internet dependency for local router administration.

<details>
<summary>Preview the responsive About page (sample data)</summary>

![About page with device information and project credits](docs/about-preview.png)

</details>

## Supported Hardware

| Attribute | Target Device Specification |
|---|---|
| **Device** | TOZED ZLT S12 PRO (`tozed,zlt-s12-pro`) |
| **Platform / Architecture** | `ramips/mt7621` (`mipsel_24kc`, MT7621A 2C/4T) |
| **Memory / Flash** | 256 MiB DDR3 RAM (~243 MiB usable) / 16 MiB SPI NOR (`16,064 KiB` firmware partition) |
| **Ethernet & Wi-Fi** | MT7530 4-port DSA switch (`br-lan`), MT7603E (2.4 GHz HT20), MT7612E (5 GHz VHT80) |
| **Verified Internal Modem** | TOZED LT72-A (Unisoc SL8563, USB `1782:4055`, CDC NCM) |
| **Target OpenWrt Baseline** | **OpenWrt `25.12.6`** (Linux `6.12.112`, `apk` package manager) |

See [SUPPORTED_DEVICES.md](SUPPORTED_DEVICES.md) for hardware compatibility checks and multi-modem caveats.

## Built-In Features

These components are part of the `v1.0.0-rc14` image. Their behaviour on a physical router has not yet been formally accepted (see [Known Limitations](#known-limitations)).

- **Modern Web Interface:** Argon Theme (`v3.2.2`, offline-safe defaults), Argon Config, LuCI Dashboard, and LAN-only `ttyd` Web Terminal.
- **TOZED LT72-A LTE Management:** `3ginfo-lite` signal telemetry, AT Commands Terminal, and `modemband` LTE band selection (`B3` 1800 MHz, `B8` 900 MHz, `B40` 2300 MHz) with exact bitwise mask decoding and zero-mask safety guards.
- **Cold-Boot Reliability:** Dynamic USB `1782:4055` serial port discovery, `flock`-serialized AT locking, boot + hotplug band restoration (`modemband-restore`), and targeted LTE interface recovery (`modem-watchdog`) without restarting LAN or Wi-Fi.
- **Smart Hardware LEDs:** Dynamic LTE link/5-bar signal LED monitor (with `CSQ=99` RSRP fallback) and dual-AP Wi-Fi LED monitor (independent of STA/WAN state).
- **Lightweight Monitoring:** RAM-only `/tmp/rrd` `collectd` statistics (CPU, RAM, LAN/LTE interface traffic, system load, uptime; 60s interval; zero flash writes).
- **Clean Home-LTE Scope:** Excludes USB Extroot, ZRAM, VPN/proxy suites, Samba/FTP, SQM, multi-WAN, Docker, AdGuard Home, and heavy wallpapers.

## First-Boot Security & Default Configuration

| Setting | Factory Default |
|---|---|
| **Hostname** | `CeylonWRT` |
| **LAN Management IP** | `192.168.2.1` (`255.255.255.0`, DHCP enabled) |
| **Primary Internet** | LTE SIM (`LTE` interface, `metric 2`, auto-start enabled) |
| **Country / Timezone** | `LK` / `Asia/Colombo` (`IST-5:30`) |
| **Default SSIDs** | `CeylonWRT_2.4G` (HT20) & `CeylonWRT_5G` (VHT80, Ch 36), WPS disabled |
| **First-Boot Wi-Fi State** | Both APs enabled with a device-local random WPA2-PSK AES/CCMP passphrase |
| **Root Password** | **Unset** (never ships a shared static password — set a strong password on first login) |
| **Management Exposure** | Dropbear SSH, `ttyd`, and LuCI restricted to LAN; `firewall4` blocks WAN input |

## Documentation

- [Installation Guide](INSTALLATION.md) — Prerequisites, SHA-256 verification, `sysupgrade -T` board check, and first-boot setup.
- [Recovery Guide](RECOVERY.md) — Failsafe mode, factory reset, and UART/TFTP `initramfs` recovery notes.
- [Building Guide](BUILDING.md) — GitHub Actions cloud builds (`ubuntu-24.04`) and independent Linux CLI builds.
- [Supported Devices](SUPPORTED_DEVICES.md) — Hardware matrix and non-LT72-A modem limitations.
- [Troubleshooting](TROUBLESHOOTING.md) — Diagnostics for LTE initialization, bands, LEDs, and LuCI.
- [Roadmap](ROADMAP.md) & [Changelog](CHANGELOG.md) — Project milestones and version history.

## Responsible Flashing Warning

> **WARNING:** Flashing custom firmware carries inherent risk. Never power off the router during flashing, never force-flash (`sysupgrade -F`) an unverified or mismatched image, and never write to read-only bootloader (`mtd0`) or `factory` (`mtd3`) partitions. Always verify `SHA256SUMS` and back up your current configuration before upgrading.

## Known Limitations

- **Hardware acceptance pending:** The `v1.0.0-rc14` image has been built and inspected (SquashFS contents, package provenance, release review), but factory reset, cold-boot LTE recovery, LED behaviour and first-boot HTTPS have not been accepted on a physical router for OpenWrt `25.12.6` (Phases G–H).
- **Not a stable release:** RC14 is a Pre-release. The [RC15 test build](docs/RC15_REVIEW.md) awaits clearance. Later changes are tracked in [CHANGELOG.md](CHANGELOG.md).
- **Modem Hardware:** Custom LTE scripts target **TOZED LT72-A (`1782:4055`)**; other internal modem revisions safely skip LT72-A commands without breaking base routing.
- **Physical UART/TFTP Recovery:** Official OpenWrt `25.12.6` `initramfs-kernel.bin` is verified available, but physical UART/TFTP recovery has not been exercised on hardware (`NOT TESTED`).
- **Binary Wi-Fi Firmware:** MediaTek `mt76` Wi-Fi radio firmware blobs included via official OpenWrt `25.12.6` are governed by MediaTek's redistributable binary firmware license (see [THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md)).

## Contributing, Security & Licensing

- Contributions welcome — read [CONTRIBUTING.md](CONTRIBUTING.md) and [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).
- Report security issues privately via [SECURITY.md](SECURITY.md).
- Original CeylonWRT code is licensed under **GPL-2.0-only** ([LICENSE](LICENSE)). See [NOTICE](NOTICE), [THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md), and [SOURCE_AVAILABILITY.md](SOURCE_AVAILABILITY.md) for full open-source credits and compliance details.
- Repository: https://github.com/MadhukaH/CeylonWRT
