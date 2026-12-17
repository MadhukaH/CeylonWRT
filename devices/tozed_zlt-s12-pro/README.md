# Device Profile: TOZED ZLT S12 PRO (`tozed_zlt-s12-pro`)

| Specification | Verified Value |
|---|---|
| **Board Name** | `tozed,zlt-s12-pro` |
| **OpenWrt Target / Subtarget** | `ramips/mt7621` (`mipsel_24kc`) |
| **SoC** | MediaTek MT7621A (2 cores / 4 threads, MIPS32r2) |
| **RAM** | 256 MiB DDR3 (~243.2 MiB usable) |
| **SPI NOR Flash** | 16 MiB Macronix `mx25l12805d` (`64 KiB` erase block) |
| **Firmware Partition (`mtd4`)** | `16,064 KiB` (`15.6875 MiB` hard ceiling) |
| **Ethernet Switch** | MediaTek MT7530 DSA (`lan1`, `lan2`, `lan3`, `wan` bridged into `br-lan`) |
| **2.4 GHz Radio** | MediaTek MT7603E (`kmod-mt7603`, EEPROM in RO `factory@0x0`) |
| **5 GHz Radio** | MediaTek MT7612E (`kmod-mt76x2`, EEPROM in RO `factory@0x8000`) |
| **Internal LTE Modem** | TOZED LT72-A (Unisoc SL8563, USB `1782:4055`, CDC NCM) |
| **Protected RO Partitions** | `mtd0` `u-boot` (192 KiB), `mtd1` `u-boot-env` (32 KiB), `mtd2` `tozed-conf` (32 KiB), `mtd3` `factory` (64 KiB) |

> **Hardware Safety Note:** `mtd0`–`mtd3` are hardware read-only in the official OpenWrt Device Tree. TechDisk WRT never modifies the bootloader, OEM config, Wi-Fi RF calibration EEPROMs, hardware MAC address, or LTE modem firmware/IMEI.
