# Contributing to TechDisk WRT

Thank you for your interest in contributing to **TechDisk WRT – Home LTE Edition**.

## Principles

- **Lightweight & Focused:** Home LTE Edition targets reliable daily household LTE routing on constrained 16 MiB SPI NOR hardware. Keep flash usage, RAM footprint, and idle CPU minimal.
- **No Excluded Bloat:** Pull requests adding VPN suites, proxy suites, Samba/FTP, Extroot, ZRAM, Docker, or large raster wallpapers will not be accepted for Home LTE Edition.
- **Zero External Dependencies:** Firmware runtime must function 100% offline with zero telemetry, ads, or private authentication keys.
- **Hardware Safety First:** Never modify bootloader (`mtd0`), `u-boot-env` (`mtd1`), OEM config (`mtd2`), `factory` (`mtd3`), or modem IMEI/calibration data.

## Code & Hygiene Standards

1. **Line Endings & Encoding:** Strictly Unix **LF (`\n`)** and **UTF-8 without BOM**.
2. **Router Runtime Scripts (`files/`):** Must be strictly compatible with OpenWrt **BusyBox `ash`** (`sh -n` clean). Do not use Bashisms.
3. **Build Scripts (`scripts/`):** Bash with `set -euo pipefail`, safe path validation, and ShellCheck compliance.
4. **Patches (`patches/`):** Maintainable unified diffs (`--fuzz=0`) documenting upstream version, commit SHA, original hash, defect, and fix.
5. **Security Hygiene:** Never submit passwords, tokens, SSH keys, MAC addresses, IMEI/IMSI/ICCID, router backups, or personal workstation paths.

## Submitting Changes

1. Fork https://github.com/MadhukaH/TechDisk-WRT and create a topic branch from `main`.
2. Run local static checks (`bash tests/static-qa.sh`) on Linux or Git Bash.
3. Open a Pull Request using the PR template and clearly describe what was statically validated vs physically tested on hardware.

All original contributions to TechDisk WRT are accepted under **GPL-2.0-only**.
