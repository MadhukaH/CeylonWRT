# TechDisk WRT — Home LTE Edition

**Smarter Connectivity. Open Possibilities.**

> **Project Status: UNDER ACTIVE DEVELOPMENT (`v1.0.0-dev`)**  
> No official prebuilt firmware release has been published yet. Cloud build execution, OpenWrt `25.12.6` firmware validation, and physical hardware testing are scheduled for upcoming development phases. Do not flash unverified builds onto production routers.

[සිංහල අනුවාදය (Sinhala README)](README_SI.md)

---

## Overview

**TechDisk WRT – Home LTE Edition** is an independent, lightweight, open-source custom OpenWrt firmware project designed for reliable everyday household LTE internet on the **TOZED ZLT S12 PRO** router (`ramips/mt7621`).

Unlike runtime overlay setups that break after a factory reset, TechDisk WRT embeds its web interface, LTE modem tooling, band-lock persistence, targeted cold-boot recovery, dual-band smart Wi-Fi LED monitor, LTE signal LED monitor, and lightweight RAM-only statistics directly into the immutable SquashFS (`/rom`) filesystem.

TechDisk WRT is **100% independently buildable** from official OpenWrt and public open-source repositories — with **zero** DiluWRT authentication tokens, zero private repositories, zero telemetry, and zero internet dependency for local router administration.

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

## Planned Built-In Features

- **Modern Web Interface:** Argon Theme (`v3.2.2`, offline-safe defaults), Argon Config, LuCI Dashboard, and LAN-only `ttyd` Web Terminal.
- **TOZED LT72-A LTE Management:** `3ginfo-lite` signal telemetry, AT Commands Terminal, and `modemband` LTE band selection (`B3` 1800 MHz, `B8` 900 MHz, `B40` 2300 MHz) with exact bitwise mask decoding and zero-mask safety guards.
- **Cold-Boot Reliability:** Dynamic USB `1782:4055` serial port discovery, `flock`-serialized AT locking, boot + hotplug band restoration (`modemband-restore`), and targeted LTE interface recovery (`modem-watchdog`) without restarting LAN or Wi-Fi.
- **Smart Hardware LEDs:** Dynamic LTE link/5-bar signal LED monitor (with `CSQ=99` RSRP fallback) and dual-AP Wi-Fi LED monitor (independent of STA/WAN state).
- **Lightweight Monitoring:** RAM-only `/tmp/rrd` `collectd` statistics (CPU, RAM, LAN/LTE interface traffic, system load, uptime; 60s interval; zero flash writes).
- **Clean Home-LTE Scope:** Excludes USB Extroot, ZRAM, VPN/proxy suites, Samba/FTP, SQM, multi-WAN, Docker, AdGuard Home, and heavy wallpapers.

## First-Boot Security & Default Configuration

| Setting | Factory Default |
|---|---|
| **Hostname** | `TechDisk-WRT` |
| **LAN Management IP** | `192.168.2.1` (`255.255.255.0`, DHCP enabled) |
| **Primary Internet** | LTE SIM (`LTE` interface, `metric 2`, auto-start enabled) |
| **Country / Timezone** | `LK` / `Asia/Colombo` (`IST-5:30`) |
| **Default SSIDs** | `TechDisk_2.4G` (HT20) & `TechDisk_5G` (VHT80, Ch 36), WPS disabled |
| **First-Boot Wi-Fi State** | **Both APs DISABLED** until administrator sets private WPA2-PSK AES/CCMP credentials over Ethernet |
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

- **Under Development:** OpenWrt `25.12.6` firmware builds and physical factory-reset verification have not yet been executed (planned in Phases C–H).
- **Modem Hardware:** Custom LTE scripts target **TOZED LT72-A (`1782:4055`)**; other internal modem revisions safely skip LT72-A commands without breaking base routing.
- **Physical UART/TFTP Recovery:** Official OpenWrt `25.12.6` `initramfs-kernel.bin` is verified available, but physical UART/TFTP recovery has not been exercised on hardware (`NOT TESTED`).
- **Binary Wi-Fi Firmware:** MediaTek `mt76` Wi-Fi radio firmware blobs included via official OpenWrt `25.12.6` are governed by MediaTek's redistributable binary firmware license (see [THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md)).

## Contributing, Security & Licensing

- Contributions welcome — read [CONTRIBUTING.md](CONTRIBUTING.md) and [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md).
- Report security issues privately via [SECURITY.md](SECURITY.md).
- Original TechDisk WRT code is licensed under **GPL-2.0-only** ([LICENSE](LICENSE)). See [NOTICE](NOTICE), [THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md), and [SOURCE_AVAILABILITY.md](SOURCE_AVAILABILITY.md) for full open-source credits and compliance details.
- Repository: https://github.com/MadhukaH/TechDisk-WRT
