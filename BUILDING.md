# Building CeylonWRT

CeylonWRT supports reproducible, zero-secret builds via **GitHub Actions** (recommended) or any standard **Linux x86_64** machine (Ubuntu 24.04 LTS recommended).

## Build Architecture

- **Primary Method:** Official OpenWrt `25.12.7` ImageBuilder (`ramips/mt7621`, `apk`).
- **Secondary Method (SDK-built packages):** The matching OpenWrt `25.12.7` SDK builds native `mipsel_24kc` `.apk` packages from sources pinned in `config/third-party.lock` (see `scripts/build-sdk-packages.sh`):
  1. `techdisk-lte-band-manager` â€” the clean-room GPL-2.0-only package that `PROVIDES` `modemband` (internal names keep the legacy `techdisk` prefix).
  2. `luci-theme-argon` and `luci-app-argon-config` (Argon `v3.2.2`), `luci-app-3ginfo-lite` and `luci-app-modemband`, built from their pinned upstream source commits; project patches from `patches/` are applied afterwards by `scripts/apply-patches.sh`.
  3. `luci-app-atcommands` (pinned source, patched for RFC 8259 JSON compliance).
  4. `collectd` + required lightweight plugins (built locally without MQTT).
- **Integrity and provenance:** The ImageBuilder and SDK archives are verified against the GPG-signed OpenWrt `sha256sums` (pinned key and fingerprints in `config/release.conf` and `packages/keys/`) and pinned SHA-256 values. SDK package feeds are not pinned to the signed `feeds.buildinfo`, so the provenance of every installed package is reviewed after the build (see [docs/RC14_BINARY_PROVENANCE.md](docs/RC14_BINARY_PROVENANCE.md)). Builds are not claimed to be bit-for-bit reproducible.

## Option 1 â€” GitHub Actions Cloud Build (Recommended, Free on Public Repos)

No local Linux VM, WSL2, or Docker installation is required.

1. Open **Actions** on https://github.com/MadhukaH/CeylonWRT/actions.
2. Select **Build Firmware** (`build-firmware.yml`) and click **Run workflow**.
3. Choose approved inputs:
   - `device`: `tozed_zlt-s12-pro`
   - `openwrt_release`: `25.12.7`
   - `firmware_version`: e.g. `1.0.0`
4. The workflow automatically:
   - Runs static QA and security hygiene checks (`tests/static-qa.sh`).
   - Compiles required native `.apk` packages with the matching OpenWrt `25.12.7` SDK.
   - Downloads and verifies the official OpenWrt `25.12.7` ImageBuilder (GPG-signed checksums and pinned SHA-256) and stages the SDK-built `.apk` packages for it.
   - Stages `files/` and applies verified zero-fuzz unified patches (`patches/`).
   - Builds the firmware image, checks the `16,064 KiB` flash limit and overlay headroom, inspects SquashFS contents (`unsquashfs`), and uploads artifacts (`sysupgrade.bin`, `SHA256SUMS`, `package-manifest.txt`, `build-info.json`, `release-notes.md`, `corresponding-source.tar.gz`).

## Option 2 â€” Independent Linux x86_64 Command-Line Build

On Ubuntu 24.04 LTS (native Linux filesystem, at least 15 GiB free disk):

```bash
sudo apt-get update
sudo apt-get install -y --no-install-recommends \
  build-essential libncurses-dev gawk git unzip zstd wget curl \
  python3 file rsync jq patch squashfs-tools ca-certificates gnupg \
  gettext libelf-dev libssl-dev zlib1g-dev swig time

git clone https://github.com/MadhukaH/CeylonWRT.git
cd CeylonWRT

bash tests/static-qa.sh
bash scripts/validate-env.sh sdk
bash scripts/fetch-openwrt.sh sdk tozed_zlt-s12-pro 25.12.7
bash scripts/build-sdk-packages.sh tozed_zlt-s12-pro 25.12.7

bash scripts/fetch-openwrt.sh imagebuilder tozed_zlt-s12-pro 25.12.7
bash scripts/prepare-packages.sh tozed_zlt-s12-pro 25.12.7 build/sdk-packages
bash scripts/apply-patches.sh tozed_zlt-s12-pro 25.12.7
bash scripts/build-firmware.sh tozed_zlt-s12-pro 25.12.7 1.0.0
```

Outputs are placed in `dist/`. To clean build directories safely:
```bash
bash scripts/clean.sh --keep-downloads
```

## RC28 compatibility

Use version `1.0.0-rc28` for candidate builds. OpenWrt 25.12.7 uses r33553-be3d18fc70. The original ramips board script and comgt NCM script match the previously reviewed hashes. Fresh and preserved-settings provisioning restricts /etc/config/wireless to mode 0600. Check permissions again after LuCI saves on hardware. Existing administrator passwords and SSH keys remain device-specific. Rotate exposed credentials privately.

The historical 25.12.6 source workflows and RC21 clearance do not cover RC28. Stable distribution remains blocked pending new matching source evidence, review and hardware validation.

## RC29 Web Terminal

Use version `1.0.0-rc29`. The SDK rebuilds ttyd 1.7.7-r2 from the pinned OpenWrt packages recipe. The MIT source archive, patched recipe and patch are in sdk-source.tar.gz. Only the terminal TLS listener negotiates HTTP/1.1 so the WebSocket handshake supplies the Host header for origin validation. The LuCI HTTPS server is unchanged.

Fresh installs require explicit opt-in, a root password and the LAN interface. Keep HTTPS configured. The service runs /bin/login with origin checking. A settings-preserving upgrade keeps the enabled flag. Provisioning replaces only the exact known RC28 emergency init script if restored from backup. No runtime binary rewriting is needed. Confirm login in Chrome and verify the LAN listener after reboot on hardware.
