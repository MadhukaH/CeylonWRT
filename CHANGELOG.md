# Changelog

All notable changes to **CeylonWRT – Home LTE Edition** will be documented in this file. (Internal file, package and variable names still use the legacy `techdisk` prefix; they are not user-facing.)

## [Unreleased] — after the RC15 test build

- `8695f1e` excludes inactive netifd leases from the hardware report and distinguishes radio command failures in modem logs.

## [v1.0.0-rc15] — hardware test build

- `d3711db` restores saved LT72-A bands after a zero mask on cold boot and checks for EDGE fallback. See the [candidate review](docs/RC15_REVIEW.md).

These changes are **not** part of any published image. Several touch `files/`, so the next firmware needs its own build, source review and release clearance (`config/release-clearance.json` is bound to the RC14 build commit).

### Fixed
- LTE: `lt72a_detect_at_port` compared device nodes with the `/dev/lt72a-ncm` symlink stored in `network.LTE.device`, so the NCM control port (`:1.8`) was never excluded and the fallback loop could select it for AT commands. The symlink is now resolved and `:1.8` is skipped explicitly.
- LTE: after a band change the radio is switched off with `AT+CFUN=0`; a failed or timed-out `AT+CFUN=1` used to leave it disabled, and a later restore would see the correct band mask and stop. `AT+CFUN=1` is now always attempted (3 tries), failures are logged distinctly, and an aborted sequence makes one bounded recovery attempt.
- LTE: `lt72a_at_trylock` bounds the AT command itself with `timeout`.
- Security tooling: `scripts/security-audit.sh` also rejects PKCS#8, encrypted, DSA and PGP private key blocks and common token prefixes (it previously matched only RSA, EC and OPENSSH keys and GitHub tokens).
- Build tooling: `assert_valid_version` no longer accepts a version with an embedded newline, and the `printf | grep -q` pattern flagged by ShellCheck SC2337 is gone, so ShellCheck 0.12 passes with the CI flags.
- Image validation also refuses ECDSA host keys, `authorized_keys` and the `uhttpd` certificate and key inside the SquashFS.

### Added
- Tests: `tests/security-audit-test.sh`, `tests/build-helpers-test.sh`, and radio-cycle and AT-port scenarios in `tests/modem-safety-test.sh`; all are wired into `tests/static-qa.sh`.
- [docs/ENGINEERING_HANDOVER.md](docs/ENGINEERING_HANDOVER.md): architecture, commands, release process, known defects, acceptance status and the path from RC14 to a stable release.
- [docs/HARDWARE_ACCEPTANCE.md](docs/HARDWARE_ACCEPTANCE.md): phased checklist, proposed acceptance criteria and result record for testing an image on a real router, and `scripts/router-acceptance-check.sh`, a read-only report (settings, Wi-Fi, LTE, services, exposure, credentials, built-in files) that never prints keys, hashes or identifiers. `tests/router-check-test.sh` proves it is read-only and runs it against a fake root.

### Changed
- Naming: the project and copyright name in `NOTICE`, `licenses/README.md`, the `config/third-party.lock` header, the maintainer and copyright lines of `techdisk-lte-band-manager` and the script headers is now `CeylonWRT` (maintainer decision; it replaces the old "TechDisk" wording). Internal identifiers keep the legacy `techdisk` prefix until a settings-migration step exists. Only comments and metadata changed; no behaviour changed.

### Documentation
- Status wording in README, README_SI, ROADMAP, INSTALLATION, RECOVERY, SUPPORTED_DEVICES, SECURITY, SOURCE_AVAILABILITY and BUILDING now reflects the published RC14 Pre-release; the patch inventory and third-party package provenance were corrected.

## [v1.0.0-rc14] — 2026-12-18 (GitHub Pre-release, not stable)

- OpenWrt `25.12.6` (`r33311-981c978eff`, Linux `6.12.112`, `apk`), target `ramips/mt7621`, device `tozed,zlt-s12-pro`; image `CeylonWRT-v1.0.0-rc14-S12-PRO-sysupgrade.bin`, SHA-256 `d43ee372459370a52422fb460ff55d74bb480eb78252047434d53d7ff58942a8`.
- Built by the *Build Firmware* workflow from commit `9516fe0fe6742cf1c84a41c23bcca853cd695d3c`; release approved on the evidence in [docs/RC14_RELEASE_DECISION.md](docs/RC14_RELEASE_DECISION.md) (199 installed package identities accounted for: 184 signed OpenWrt checksum matches and 15 SDK-built packages; source bundle SHA-256 `d3f36305c41bf40b92a9c19abe4fd42cc4edfdc2832ae661b18eef9153f516e9`). The review is evidence-based; it is not a legal warranty and does not attest reproducibility or exact compiler inputs.
- The release was created manually: the *Controlled Draft Release* workflow failed twice with `HTTP 403: Resource not accessible by integration` when creating the draft (cause not yet identified).
- Open items: hardware acceptance (factory reset, cold boot, live LTE, LEDs, HTTPS), the upstream `cgi-io` licence clarification ([openwrt/packages#31846](https://github.com/openwrt/packages/issues/31846), no maintainer answer recorded), and the GHCR package archive (workflow has not been run).

## Earlier candidate work

| Candidate | Development milestone |
| --- | --- |
| RC1–RC2 | Firmware foundation, build verification and LTE discovery |
| RC3 | CeylonWRT branding and login layout |
| RC4 | Compact Argon sidebar and controls |
| RC5 | Both Wi-Fi bands enabled with device-local credentials |
| RC6–RC7 | ASCII login banner and revised W glyph |
| RC8–RC9 | Accessible login fields and responsive Argon artwork |
| RC10 | Pinned modem and Argon package sources |
| RC11 | Adaptive transparent browser icons |
| RC12 | Responsive About card |
| RC13 | Factory system description and notes |

These milestones summarize development history. See individual build manifests for exact image contents.

### Added (Phases D–E)
- Original CeylonWRT SVG branding, local Argon styling, SSH banner and LuCI About page.
- Candidate build configuration and branding checks.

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
