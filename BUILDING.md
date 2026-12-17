# Building TechDisk WRT

TechDisk WRT supports reproducible, zero-secret builds via **GitHub Actions** (recommended) or any standard **Linux x86_64** machine (Ubuntu 24.04 LTS recommended).

## Build Architecture

- **Primary Method:** Official OpenWrt `25.12.6` ImageBuilder (`ramips/mt7621`, `apk`).
- **Secondary Method (Required Packages):** Matching OpenWrt `25.12.6` SDK builds native `mipsel_24kc` `.apk` packages for:
  1. `luci-app-atcommands` (not present in `4IceG/Modem-extras-apk`, patched for RFC 8259 JSON compliance).
  2. `collectd` + required lightweight plugins (missing from official `25.12.6` feeds due to an upstream `collectd-mod-mqtt` configure break; compiled cleanly without `mqtt`).
- **Third-Party Native APKs:** Pinned official native `.apk` packages (`luci-theme-argon v3.2.2`, `luci-app-argon-config v3.2.2`, `luci-app-3ginfo-lite`, `luci-app-modemband`, `modemband`) verified by SHA-256 and APK public key.

## Option 1 — GitHub Actions Cloud Build (Recommended, Free on Public Repos)

No local Linux VM, WSL2, or Docker installation is required.

1. Open **Actions** on https://github.com/MadhukaH/TechDisk-WRT/actions.
2. Select **Build Firmware** (`build-firmware.yml`) and click **Run workflow**.
3. Choose approved inputs:
   - `device`: `tozed_zlt-s12-pro`
   - `openwrt_release`: `25.12.6`
   - `firmware_version`: e.g. `1.0.0`
4. The workflow automatically:
   - Runs static QA and security hygiene checks (`tests/static-qa.sh`).
   - Compiles required native `.apk` packages with the matching OpenWrt `25.12.6` SDK.
   - Downloads and SHA-256-verifies the official OpenWrt `25.12.6` ImageBuilder and pinned third-party `.apk` packages.
   - Stages `files/` and applies verified zero-fuzz unified patches (`patches/`).
   - Builds the firmware image, checks the `16,064 KiB` flash limit and overlay headroom, inspects SquashFS contents (`unsquashfs`), and uploads artifacts (`sysupgrade.bin`, `SHA256SUMS`, `package-manifest.txt`, `build-info.json`, `release-notes.md`, `corresponding-source.tar.gz`).

## Option 2 — Independent Linux x86_64 Command-Line Build

On Ubuntu 24.04 LTS (native Linux filesystem, at least 15 GiB free disk):

```bash
sudo apt-get update
sudo apt-get install -y --no-install-recommends \
  build-essential libncurses-dev gawk git unzip zstd wget curl \
  python3 file rsync jq patch squashfs-tools ca-certificates gnupg \
  gettext libelf-dev libssl-dev zlib1g-dev swig time

git clone https://github.com/MadhukaH/TechDisk-WRT.git
cd TechDisk-WRT

bash tests/static-qa.sh
bash scripts/validate-env.sh sdk
bash scripts/fetch-openwrt.sh sdk tozed_zlt-s12-pro 25.12.6
bash scripts/build-sdk-packages.sh tozed_zlt-s12-pro 25.12.6

bash scripts/fetch-openwrt.sh imagebuilder tozed_zlt-s12-pro 25.12.6
bash scripts/prepare-packages.sh tozed_zlt-s12-pro 25.12.6 build/sdk-packages
bash scripts/apply-patches.sh tozed_zlt-s12-pro 25.12.6
bash scripts/build-firmware.sh tozed_zlt-s12-pro 25.12.6 1.0.0
```

Outputs are placed in `dist/`. To clean build directories safely:
```bash
bash scripts/clean.sh --keep-downloads
```
