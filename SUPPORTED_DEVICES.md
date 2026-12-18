# Supported Devices

## Officially Targeted Device

### TOZED ZLT S12 PRO (`tozed_zlt-s12-pro`)

| Field | Details |
|---|---|
| **OpenWrt Profile** | `tozed_zlt-s12-pro` (`supported_devices: ["tozed,zlt-s12-pro"]`) |
| **Target / Subtarget** | `ramips/mt7621` |
| **Architecture** | `mipsel_24kc` |
| **CPU** | MediaTek MT7621A (2 physical cores / 4 threads, MIPS32r2) |
| **RAM** | 256 MiB DDR3 (~243.2 MiB kernel usable) |
| **Flash** | 16 MiB SPI NOR (`mx25l12805d`, `64 KiB` erase block, `16,064 KiB` firmware partition) |
| **Ethernet** | MediaTek MT7530 DSA 4-port Gigabit switch (`lan1`, `lan2`, `lan3`, `wan` bridged into `br-lan`) |
| **Wireless** | 2.4 GHz MT7603E (`14c3:7603`) + 5 GHz MT7612E (`14c3:7662`) |
| **Verified LTE Modem** | TOZED LT72-A (Unisoc / Spreadtrum SL8563, USB `1782:4055`, CDC NCM) |
| **CeylonWRT Status** | **Pre-release** (`v1.0.0-rc14` published for OpenWrt `25.12.6`; reference hardware was verified on OpenWrt `24.10.8`; hardware acceptance of the `25.12.6` image is pending Phases G–H) |

## Hardware & Modem Variant Caveats

Before installing a future CeylonWRT release on a TOZED ZLT S12 PRO unit, verify:
1. `board_name` matches `tozed,zlt-s12-pro` and `mtd4` (`firmware`) equals `16,064 KiB` (`0x0fb0000`).
2. Internal LTE modem USB VID:PID:
   - **`1782:4055` (TOZED LT72-A):** Primary target for all LTE telemetry, band-locking, watchdog, and signal LED scripts.
   - **Other modem revisions (`UNKNOWN` / `UNSUPPORTED`):** Base routing, Wi-Fi, LuCI, Argon, Dashboard, `ttyd`, and Wi-Fi LED operate normally, while LT72-A scripts safely detect the VID:PID mismatch and exit without issuing incompatible AT commands.
3. Never install this firmware on other TOZED models (such as ZLT S10G, S11, S12 non-Pro, or X28).
