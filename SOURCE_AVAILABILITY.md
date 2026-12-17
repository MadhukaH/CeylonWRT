# Source Code Availability & Corresponding Source Distribution

Public binary distribution requires a completed corresponding-source review. The current build bundle contains TechDisk source and build instructions. It does not yet establish complete corresponding-source coverage for every bundled upstream component.

## 1. TechDisk WRT Original Code, Patches & Build Scripts

Every controlled firmware build produced by `.github/workflows/build-firmware.yml` and `scripts/generate-manifest.sh` generates and attaches:

- `corresponding-source.tar.gz` — complete snapshot of all TechDisk WRT original scripts (`files/`), unified upstream patches (`patches/`), declarative configurations (`config/`, `devices/`), pinned lockfile (`config/third-party.lock`), build automation (`scripts/`), and license documentation.
- `package-manifest.txt` — exact list and version of every package embedded inside the firmware SquashFS image.
- `build-info.json` — exact Git commit SHA, OpenWrt release revision (`v25.12.6`, `r33311-981c978eff`), kernel version (`6.12.112`), and SHA-256 checksums.

## 2. Upstream Corresponding Sources

All upstream packages built into TechDisk WRT are reproducible from exact pinned public sources:

- **OpenWrt `25.12.6` Base & Kernel `6.12.112`:** https://downloads.openwrt.org/releases/25.12.6/ and https://github.com/openwrt/openwrt/tree/v25.12.6
- **OpenWrt Packages (`collectd` `5.12.3`):** https://github.com/openwrt/packages/tree/eea195a6e57b8a2558d287c54f43dc0e1bbd8092/utils/collectd
- **Argon Theme (`v3.2.2`):** https://github.com/jerrykuku/luci-theme-argon/tree/v3.2.2
- **4IceG Modem Applications:**
  - `luci-app-3ginfo-lite`: https://github.com/4IceG/luci-app-3ginfo-lite (commit `060026c1c7f25876e930638ab82f4e8fa85112f4`)
  - `luci-app-atcommands`: https://github.com/4IceG/luci-app-atcommands (commit `5bc400c523c9331b19761d3ef95624e244161eb3`)
  - `luci-app-modemband`: https://github.com/4IceG/luci-app-modemband (commit `9d2477269726be7b40f4b9f526f1ca25c6b748ff`)
  - `Modem-extras-apk`: https://github.com/4IceG/Modem-extras-apk (commit `2e49ffffb6649f1b66d7a2d74161a375eec89e0d`)

The pinned 3ginfo-lite and modemband source recipes report versions older than the selected APKs. Confirm the exact sources and build inputs for those APKs before distributing firmware publicly. The current archive also omits full upstream OpenWrt and package sources.

## 3. Source Requests

If any archived upstream source tarballs are required for compliance verification alongside an official TechDisk WRT release, open an issue at https://github.com/MadhukaH/TechDisk-WRT/issues referencing the exact release tag and `build-info.json`.
