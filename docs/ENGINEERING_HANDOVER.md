# CeylonWRT engineering handover

Written 2026-12-18 after an independent audit of the repository, the published `v1.0.0-rc14` Pre-release and the GitHub Actions history. Everything here was checked against the repository, the downloaded release assets or the GitHub API unless it says otherwise. Earlier reports were treated as leads, not as proof.

This document contains no credentials, private paths or router backups, and must stay that way.

## 1. Current state

| Item | State |
| --- | --- |
| Product | CeylonWRT – Home LTE Edition for TOZED ZLT S12 PRO (`tozed,zlt-s12-pro`, `ramips/mt7621`, `mipsel_24kc`), internal modem TOZED LT72-A (USB `1782:4055`, CDC NCM) |
| Base | OpenWrt `25.12.6` (`r33311-981c978eff`, Linux `6.12.112`, `apk`) built with the official ImageBuilder plus SDK-built packages |
| Published release | [`v1.0.0-rc14`](https://github.com/MadhukaH/CeylonWRT/releases/tag/v1.0.0-rc14), a GitHub **Pre-release**, tag at build commit `9516fe0fe6742cf1c84a41c23bcca853cd695d3c`, 12 assets uploaded manually |
| Image | `CeylonWRT-v1.0.0-rc14-S12-PRO-sysupgrade.bin`, SHA-256 `d43ee372459370a52422fb460ff55d74bb480eb78252047434d53d7ff58942a8`, 11,338,288 bytes |
| Stable release | **None.** RC14 has not been promoted and must not be silently promoted |
| Release clearance | `config/release-clearance.json` is `approved` for the RC14 build commit and source bundle only (`docs/RC14_RELEASE_DECISION.md`) |
| Hardware acceptance | **Not done** for the `25.12.6` image: factory reset, cold boot, live LTE, LEDs, first-boot HTTPS, UART/TFTP recovery |
| Router access | None was used or is authorized for this work |

`main` contained no firmware-relevant change between the RC14 build commit and the start of this audit (`git diff 9516fe0 HEAD` touched only evidence, documents, workflows and tests), so the published image corresponds to the repository as audited.

## 2. Architecture

The firmware is stock OpenWrt plus a read-only overlay (`files/`) baked into the SquashFS `/rom`, so a factory reset returns to the CeylonWRT defaults instead of stock OpenWrt.

| Layer | What it does | Where |
| --- | --- | --- |
| First boot | One-shot `uci-defaults` script, guarded by `techdisk.meta.initialized`: hostname `CeylonWRT`, LAN `192.168.2.1/24` + DHCP, `Asia/Colombo`, regulatory domain `LK`, SSIDs `CeylonWRT_2.4G` / `CeylonWRT_5G` with a per-device random WPA2 key from the kernel UUID source, WPS off, `LTE` interface (`ncm`, device `/dev/lt72a-ncm`, metric 2) in the `wan` zone, SSH/ttyd bound to LAN, `uhttpd` HTTPS redirect, RAM-only statistics | `files/etc/uci-defaults/99-techdisk-defaults` |
| Modem helpers | USB `1782:4055` discovery, AT port selection, `flock` serialised `sms_tool` access (`/var/lock/lt72a-at.lock`) | `files/usr/lib/lt72a-modem.sh` |
| Band lock | `AT+SPLBAND` handler for LT72-A (`B3 B8 B40` default), exact bitmask decode, all-zero guard, `AT+CFUN` cycle, UCI persistence; clean-room `modemband` provider | `files/usr/share/modemband/17824055`, `packages/techdisk-lte-band-manager/` |
| Services | `modemband-restore` (S92), `modem-watchdog` (S93, boot-time one-shot, max 3 targeted `ifup` attempts), `modem-leds` (S94, 5-bar RSRP/CSQ LED), `wifi-led` (S97); tty hotplug creates `/dev/lt72a-ncm` for interface `:1.8` and triggers band restore on `:1.11` | `files/etc/init.d/`, `files/usr/sbin/`, `files/etc/hotplug.d/tty/95-modemband-restore` |
| UI | Argon theme with local-only branding, About page, login wordmark, SSH banner | `branding/`, `files/www/luci-static/`, `files/usr/share/luci/menu.d/`, `files/usr/share/rpcd/acl.d/` |
| Packages | Argon `3.2.2`, `luci-app-3ginfo-lite`, `luci-app-modemband`, `luci-app-atcommands`, `collectd` plugins and the clean-room band manager are built from pinned sources by the SDK; everything else is an official signed OpenWrt package | `config/packages.txt`, `config/third-party.lock`, `scripts/build-sdk-packages.sh` |
| Patches | Applied by `scripts/apply-patches.sh` / `build-sdk-packages.sh`, `patch --fuzz=0` with hash checks (see `patches/README.md` for which files the build really uses) | `patches/` |

Internal names keep the legacy `techdisk` prefix (`99-techdisk-defaults`, `/etc/techdisk-release`, `branding/techdisk*.css`, `TECHDISK_*`, package `techdisk-lte-band-manager`). They are not user-facing and renaming them would change shipped files, so leave them unless there is a reason.

## 3. File map

| Path | Purpose |
| --- | --- |
| `config/project.conf`, `release.conf`, `device.conf`, `third-party.lock` | Versions, pinned OpenWrt archives and SHA-256 values, GPG key and fingerprints, pinned source commits |
| `config/packages.txt` | Package list handed to the ImageBuilder |
| `config/publish-allowlist.txt`, `executable-files.txt` | Allowed top-level repository entries; files that must be mode `0755` |
| `config/release-clearance.json` | Release gate: status, reviewed commit, source bundle SHA-256, evidence document |
| `config/rc14-source-map.json`, `rc14-source-variants.json` | RC14-specific source evidence map (199 package identities) |
| `scripts/` | Build (`fetch-openwrt.sh`, `build-sdk-packages.sh`, `prepare-packages.sh`, `apply-patches.sh`, `build-firmware.sh`), checks (`validate-env.sh`, `validate-firmware.sh`, `security-audit.sh`, `generate-manifest.sh`), evidence tooling for RC14, `new-local-https.ps1` |
| `scripts/router-acceptance-check.sh` | Read-only report for a router running a CeylonWRT image; used by the hardware acceptance checklist, not part of the firmware |
| `tests/` | Static QA suite and unit-style tests (see section 5) |
| `.github/workflows/` | `validate-project`, `security-check`, `build-packages`, `build-firmware`, `collect-source-evidence`, `assemble-rc14-release-source`, `inspect-source-review`, `release`, `publish-packages` (all actions pinned by SHA) |
| `docs/` | RC14 provenance, licence inventory, notice review, release review and decision, package distribution, local HTTPS |
| `devices/tozed_zlt-s12-pro/` | Device profile |

## 4. Build

Cloud build (recommended, no local Linux needed): run the **Build Firmware** workflow with `device=tozed_zlt-s12-pro`, `openwrt_release=25.12.6` and a semantic `firmware_version`. Command-line build on Ubuntu 24.04 is in [BUILDING.md](../BUILDING.md):

```bash
bash tests/static-qa.sh
bash scripts/validate-env.sh sdk
bash scripts/fetch-openwrt.sh sdk tozed_zlt-s12-pro 25.12.6
bash scripts/build-sdk-packages.sh tozed_zlt-s12-pro 25.12.6
bash scripts/fetch-openwrt.sh imagebuilder tozed_zlt-s12-pro 25.12.6
bash scripts/prepare-packages.sh tozed_zlt-s12-pro 25.12.6 build/sdk-packages
bash scripts/apply-patches.sh tozed_zlt-s12-pro 25.12.6
bash scripts/build-firmware.sh tozed_zlt-s12-pro 25.12.6 1.0.0
```

Build integrity: the OpenWrt archives are checked against the GPG-signed `sha256sums` (pinned key and fingerprints) and pinned SHA-256 values, the image size is checked against the 16,064 KiB partition, and the SquashFS is inspected for required scripts, executable bits and forbidden material (host keys, `authorized_keys`, `uhttpd` key and certificate, `urandom.seed`, tokens).

Limits that are stated, not hidden: the SDK feeds are updated at build time and are not pinned to the signed `feeds.buildinfo`; builds are not claimed to be bit-for-bit reproducible; provenance is established after the build by comparing installed packages with signed checksums (`docs/RC14_BINARY_PROVENANCE.md`). The container used for this audit could not reach `downloads.openwrt.org`, so no ImageBuilder or SDK build was run here.

## 5. Tests

```bash
bash tests/static-qa.sh                                   # everything below except ShellCheck
shellcheck -S warning scripts/*.sh scripts/lib/*.sh tests/*.sh   # CI also runs this
```

`static-qa.sh` runs: the public-repository security audit, `bash -n` on build scripts, `sh -n` on the 15 router scripts, executable-manifest and pinned GPG key checks, JSON validity, workflow SHA-pinning, branding asset checks, `node --check` on the About page, the Node tests (`tests/*.test.cjs`: clearance gate, branding, SDK APK unpacking, source inventory, RC14 map, provenance and release source), the Python tests (`login-design-test.py`, `rc14-source-archive-test.py`), and the shell tests `wifi-defaults-test.sh`, `modem-safety-test.sh`, `security-audit-test.sh`, `build-helpers-test.sh`, `router-check-test.sh` (static read-only guarantees for the router report, 23 deliberately broken variants that the guard must catch, and 34 scenarios against a fake root with stub commands; the shared sections are also compared under BusyBox ash).

Results of this audit (all actually executed in the audit container, 2026-12-18):

| Check | Result |
| --- | --- |
| `bash tests/static-qa.sh` on the unmodified RC14-era tree | PASS (18/18 Node tests, 4 Python tests, all shell tests) |
| Same suite after the fixes below | PASS |
| ShellCheck 0.12.0 with the CI flags, before the fixes | FAIL: 4 × SC2337 (the CI runner's older ShellCheck did not report it) |
| ShellCheck 0.12.0 with the CI flags, after the fixes | PASS |
| `busybox sh -n` (BusyBox 1.36.1) on the 15 router scripts | PASS |
| YAML validity of 14 files under `.github` | PASS |
| New tests against the pre-fix code (red) | FAIL as intended: PKCS#8 key accepted, newline version accepted, `AT+CFUN=1` not retried, NCM port offered |
| New tests against the fixed code (green) | PASS |

Not run, and why: ImageBuilder/SDK build (no network access to `downloads.openwrt.org`), `scripts/new-local-https.ps1` (no PowerShell here; reviewed statically), any GitHub Actions run of the new commits (not authorized), anything on a physical router (not authorized).

## 6. Independent verification of the RC14 release

- The release, tag and 12 assets match GitHub's API; all 11 files listed in the published `SHA256SUMS` match GitHub's reported SHA-256 values; the image hash equals the value in the decision record.
- The image's `fwtool` metadata names only `tozed,zlt-s12-pro`, OpenWrt `25.12.6`, `compat_version 1.1`. The SquashFS was extracted and compared: all 27 overlay files are byte-identical to `files/`, modes match `config/executable-files.txt`.
- No PEM private keys, no host keys, no `authorized_keys`, no `uhttpd` key or certificate, no `urandom.seed`, no wireless configuration (generated per device on first boot). `root` has an empty password field, so there is no shared password. `/etc/apk/keys` holds only the OpenWrt 25.12 release key. No telnet service is enabled.
- Services in `rc.d`: boot, bootcount, collectd, cron, dnsmasq, done, dropbear, firewall, gpio_switch, led, log, luci_statistics, modem-leds, modem-watchdog, modemband-restore, network, odhcpd, packet_steering, rpcd, sysctl, sysfixtime, sysntpd, system, ttyd, ubihealthd, ucitrack, uhttpd, umount, urandom_seed, urngd, wifi-led, wpad.

## 7. Release process

1. **Build Firmware** (`build-firmware.yml`) on the exact commit: produces the image, `SHA256SUMS`, manifests, source archives.
2. **Collect RC14 source review evidence** (`collect-source-evidence.yml`, input: build run id) and **Assemble RC14 release source** (`assemble-rc14-release-source.yml`): collect pinned recipe snapshots and hash-verified upstream archives and assemble the reviewed bundle. **Both are written for RC14** (fixed 199-package map, fixed recipe snapshots); a new build needs this tooling regenerated or generalised.
3. Review the evidence, write the decision under `docs/`, and set `config/release-clearance.json` to `approved` with the exact `reviewed_commit`, `source_bundle_sha256` and evidence path. `scripts/check-release-clearance.cjs` refuses anything that does not match.
4. **Controlled Draft Release** (`release.yml`): inputs `release_tag`, `build_run_id`, `artifact_name`, `source_review_run_id`, and the literal confirmation text; creates a **draft** release. Maintainer publishes it.
5. **Publish packages** (`publish-packages.yml`, input `release_tag`): optional GHCR OCI archive of the SDK APKs and sources, built with `--network=none`. It is a file archive, not an APK feed.

Never recreate, overwrite or move the `v1.0.0-rc14` release or tag.

## 8. Known defects and risks

Fixed in this audit (local commits, **not pushed**, not in any published image; details in `CHANGELOG.md`):

1. `scripts/security-audit.sh` did not detect PKCS#8, encrypted, DSA or PGP private key blocks (confirmed: the old script accepted a PKCS#8 block).
2. `assert_valid_version` accepted a version string followed by a newline and extra text (confirmed with the old function).
3. ShellCheck SC2337 (`printf | grep -q` under `pipefail`) made the CI-flag ShellCheck run fail on current ShellCheck.
4. `lt72a_detect_at_port` could select the NCM control port because it compared device nodes with the `/dev/lt72a-ncm` symlink.
5. `setbands` could leave the modem radio disabled when `AT+CFUN=1` failed after `AT+CFUN=0`; a later restore would see the right band mask and stop.
6. `lt72a_at_trylock` had no bound on the AT command itself.
7. `validate-firmware.sh` did not forbid ECDSA host keys, `authorized_keys` or the `uhttpd` key and certificate.
8. Status documents still said no release existed and the review was pending; provenance text for the third-party LuCI packages and the patch inventory were out of date.

Open (not fixed):

| # | Item | Notes |
| --- | --- | --- |
| 1 | **Hardware acceptance not done** | See section 9. Nothing about LTE, LED or reset behaviour of the `25.12.6` image is proven on hardware |
| 2 | **Controlled Draft Release workflow fails** | Two runs failed with `HTTP 403: Resource not accessible by integration` on `POST /releases` although the job token showed `contents: write`. Cause not identified: the repository's Actions settings could not be read through the audit proxy. Check *Settings → Actions → General → Workflow permissions* and any organisation or ruleset policy, then re-run on a throw-away tag before the next release |
| 3 | **`cgi-io` licence discrepancy** | Upstream issue [openwrt/packages#31846](https://github.com/openwrt/packages/issues/31846) had one unrelated comment and no maintainer answer on 2026-12-18. Do not claim complete legal clearance. The RC14 decision is evidence-based, with no legal warranty and no reproducibility or exact-input attestation |
| 4 | **Evidence tooling is RC14-specific** | See section 7, step 2. Largest engineering task before the next release |
| 5 | **GHCR package never published** | `publish-packages.yml` has zero runs. Needs approval to run for `v1.0.0-rc14`, then the package visibility must be set in GitHub (and linked to the repository) |
| 6 | **Source delivery retention** | Workflow artifacts expire (the review candidate on 2026-12-25, the assembled source and firmware artifacts on 2027-01-17). The reviewed source bundle is also a release asset; keep verified copies |
| 7 | **`SHA256SUMS` is not signed** | Release integrity rests on GitHub's HTTPS channel. Consider signing with a maintainer key or GitHub artifact attestations (maintainer decision) |
| 8 | **`modem-watchdog` runs only at boot** | If the modem re-enumerates after boot (reset, `AT+CFUN` cycle, USB glitch), nothing re-runs `ifup LTE`; hotplug only triggers band restore. Needs hardware observation before changing |
| 9 | UCI defaults for `3ginfo` and `atcommands` use `/dev/ttyUSB3` | The modem handlers detect the AT port dynamically; verify on hardware that `ttyUSB3` is the AT port and not interface `:1.8` |
| 10 | `techdisk.meta.version` is hard-coded `1.0.0` | Cosmetic and unused; the About page reads `/etc/techdisk-release` (`1.0.0-rc14`) |
| 11 | Personal phone number on the About page | `files/www/luci-static/resources/view/techdisk/about.js` contains a `tel:` link. The maintainer should confirm that it is meant to be public in every image |
| 12 | Copyright and legacy naming | **Decided by the maintainer on 2026-12-18: the project and copyright name is `CeylonWRT`, not TechDisk.** `NOTICE`, `licenses/README.md`, the `config/third-party.lock` header, the package maintainer and copyright lines and the script headers now say `CeylonWRT`. Internal identifiers keep the legacy `techdisk` prefix on purpose (`/etc/techdisk-release`, `/etc/config/techdisk` with `techdisk.meta.initialized`, `99-techdisk-defaults`, the `techdisk-lte-band-manager` package, the LuCI `techdisk` paths): renaming them needs a settings-migration step first, because `99-techdisk-defaults` exits only when it finds `techdisk.meta.initialized`, so a kept-settings upgrade would otherwise run the first-boot defaults again. The copyright holder is written as `CeylonWRT`; use a personal or legal name instead if one is wanted |
| 13 | `ttyd` is plain HTTP on LAN port 7681 | Restricted to LAN and `/bin/login`, but with no root password set, anyone on the LAN can log in until a password is set. Same exposure as LuCI's first login; documented trade-off |
| 14 | Settings migration | Flashing over another OpenWrt with settings kept makes the first-boot script overwrite them. Docs say use `sysupgrade -n` |
| 15 | Wi-Fi key discovery | The random WPA2 key is only visible in LuCI over Ethernet; there is no label or first-boot display |
| 16 | `new-local-https.ps1` not executed here | Static review: restricted ACL, CA key never written to disk, `server.key` protected by the directory ACL, IP SAN and `serverAuth` set. Needs a Windows test |
| 17 | UART/TFTP recovery | `NOT TESTED` |

## 9. Hardware acceptance plan (needs explicit authorization for each router task)

The step-by-step procedure, the result record and the read-only report script live in [HARDWARE_ACCEPTANCE.md](HARDWARE_ACCEPTANCE.md) and [`scripts/router-acceptance-check.sh`](../scripts/router-acceptance-check.sh). This section is the summary.

Nothing here may start until the maintainer authorizes the specific task. Before any flash:

1. Confirm the exact hardware identity (board name, flash layout, modem `1782:4055`) and **do not assume** the installed firmware version.
2. Verify the router's SSH host key independently before trusting the connection.
3. Take a backup and store it privately; never publish passwords, private keys or router backups.
4. Verify the image against `SHA256SUMS` and run `sysupgrade -T`; never force-flash; never touch the bootloader or `factory` partitions; keep a recovery route (physical access, serial, TFTP) ready.
5. Say whether settings are kept; use `-n` when coming from non-CeylonWRT firmware.
6. Remove only temporary access keys created for the task, after verification.

Acceptance checks, in order, recorded with date, image hash and result:

- First boot: hostname, LAN `192.168.2.1`, DHCP, `Asia/Colombo`, regulatory domain `LK`, both SSIDs up with one shared random passphrase (a 36-character UUID generated by `99-techdisk-defaults`, unique to the device and regenerated after every factory reset), root password unset then set through LuCI, first-boot HTTPS certificate generated and HTTP redirected, `new-local-https.ps1` flow and Windows trust steps.
- LTE: modem enumeration, `/dev/lt72a-ncm`, `LTE` interface up with IPv4, bands `B3/B8/B40` readable and settable, restore after reboot, AT port selection never uses `:1.8`, RSRP LED fallback when `CSQ=99`.
- Recovery behaviour: soft reboot, cold power cycle repeated (including with the SIM or modem slow to enumerate), modem re-enumeration after boot (item 8 above), `AT+CFUN` failure handling.
- Persistence: factory reset (`firstboot` and the reset button) returns to the CeylonWRT defaults with all built-in features; `sysupgrade -b` backup and restore.
- Security: no WAN-side management ports, `dropbear`/`ttyd`/LuCI reachable from LAN only, no telnet, no default password.
- LEDs, Wi-Fi LED with each radio, thermal and memory headroom, `/tmp/rrd` statistics.

## 10. Path from RC14 to a stable v1.0.0

1. **Decide what ships.** Review the local commits (`git log e58089c..HEAD`) and push them only with the maintainer's approval. They change `files/`, so they need a new build.
2. **Resolve or consciously accept the licence position** for `cgi-io` and keep claims honest (no complete legal clearance, no exact source attestation).
3. **Fix the release workflow 403** (item 2) so releases are no longer created by hand, or document the manual procedure as the official one.
4. **Generalise the evidence tooling** (item 4) or regenerate the RC14 map for the new build, then run build, evidence collection, source assembly and review for the exact release commit and update `config/release-clearance.json`.
5. **Hardware acceptance** (section 9) on a test router with the new candidate (`1.0.0-rc15` or equivalent). Record results in the repository. Fix what fails and repeat.
6. **Publish** the Pre-release with a new tag. Run the GHCR workflow and set the package public if wanted (approval needed).
7. **Promote** to stable `v1.0.0` only after steps 2 and 5 are done and the maintainer approves; build the stable tag from the accepted commit, not from RC14.

Recommended next milestone: **`v1.0.0-rc15`** containing the fixes above, built after step 3, with a documented hardware test run.

## 11. Actions that need the maintainer's approval

- Push the local commits, open a pull request, create tags or releases, or change any GitHub setting.
- Run any GitHub Actions workflow (including `publish-packages.yml` for `v1.0.0-rc14`) and change GHCR package visibility.
- Access, flash or configure the router.
- Remove or keep the personal contact details on the About page (the legal name in `NOTICE` is decided: `CeylonWRT`).
- Sign or attest release checksums.
