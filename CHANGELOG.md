# Changelog

All notable changes to **TechDisk WRT – Home LTE Edition** will be documented in this file.

## [Unreleased] — v1.0.0 candidate

### Added (Phases D–E)
- Original TechDisk SVG branding, local Argon styling, SSH banner and LuCI About page.
- Candidate build configuration and branding checks. Hardware and release validation remain pending.

## Development history

### Added (Phase B — Open-Source Architecture & Cloud Build Foundation)
- Evaluated OpenWrt `24.10.8` (EoL reference) vs OpenWrt `25.12.6` (actively supported production baseline, Linux `6.12.112`, native `apk`).
- Created sanitized public repository structure with publication allowlist (`config/publish-allowlist.txt`), `.gitignore`, `.gitattributes`, and GPL-2.0-only licensing/attribution documentation.
- Added pinned configuration files (`config/project.conf`, `config/release.conf`, `config/device.conf`, `config/packages.txt`, `config/third-party.lock`) and `tozed_zlt-s12-pro` device specification.
- Integrated all 12 sanitized TOZED LT72-A (`1782:4055`) modem, band-restoration, targeted recovery, and dynamic LED runtime scripts (`files/`).
- Authored secure first-boot & factory-reset defaults script (`files/etc/uci-defaults/99-techdisk-defaults`) with disabled initial Wi-Fi APs, LAN `192.168.2.1`, LTE metric `2`, Sri Lanka (`LK` / `Asia/Colombo`) defaults, and RAM-only `/tmp/rrd` `collectd` monitoring.
- Reconstructed and created zero-fuzz unified upstream patches (`patches/`) for `luci-app-3ginfo-lite`, `luci-app-atcommands`, and `luci-app-modemband`.
- Created modular Bash build, SDK compilation (`luci-app-atcommands` & `collectd`), validation, manifest/corresponding-source generation, and security audit scripts (`scripts/`, `tests/`).
- Created SHA-pinned, least-privilege GitHub Actions workflows (`validate-project.yml`, `security-check.yml`, `build-packages.yml`, `build-firmware.yml`, `release.yml`).
- Authored English (`README.md`) and Sinhala (`README_SI.md`) documentation, technical guides, and GitHub issue/PR templates.
