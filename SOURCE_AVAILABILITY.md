# Source Code Availability & Corresponding Source Distribution

Public binary distribution requires a completed corresponding-source review. The current build bundle contains TechDisk source and build instructions. It does not yet establish complete corresponding-source coverage for every bundled upstream component.

## 1. CeylonWRT Original Code, Patches & Build Scripts

Every controlled firmware build produced by `.github/workflows/build-firmware.yml` and `scripts/generate-manifest.sh` generates and attaches:

- `corresponding-source.tar.gz` — complete snapshot of all CeylonWRT original scripts (`files/`), unified upstream patches (`patches/`), declarative configurations (`config/`, `devices/`), pinned lockfile (`config/third-party.lock`), build automation (`scripts/`), and license documentation.
- `package-manifest.txt` — exact list and version of every package embedded inside the firmware SquashFS image.
- `build-info.json` — exact Git commit SHA, OpenWrt release revision (`v25.12.6`, `r33311-981c978eff`), kernel version (`6.12.112`), and SHA-256 checksums.

## 2. Upstream Corresponding Sources

The following sources are reference inputs. Exact correspondence with every binary remains under review.

- **OpenWrt `25.12.6` Base & Kernel `6.12.112`:** https://downloads.openwrt.org/releases/25.12.6/ and https://github.com/openwrt/openwrt/tree/v25.12.6
- **OpenWrt Packages (`collectd` `5.12.3`):** https://github.com/openwrt/packages/tree/eea195a6e57b8a2558d287c54f43dc0e1bbd8092/utils/collectd
- **Argon Theme (`v3.2.2`):** https://github.com/jerrykuku/luci-theme-argon/tree/v3.2.2
- **4IceG Modem Applications:**
  - `luci-app-3ginfo-lite`: https://github.com/4IceG/luci-app-3ginfo-lite (commit `060026c1c7f25876e930638ab82f4e8fa85112f4`)
  - `luci-app-atcommands`: https://github.com/4IceG/luci-app-atcommands (commit `5bc400c523c9331b19761d3ef95624e244161eb3`)
  - `luci-app-modemband`: https://github.com/4IceG/luci-app-modemband (commit `9d2477269726be7b40f4b9f526f1ca25c6b748ff`)
  - `Modem-extras-apk`: https://github.com/4IceG/Modem-extras-apk (commit `2e49ffffb6649f1b66d7a2d74161a375eec89e0d`)

The pinned 3ginfo-lite recipe reports 1.0.76-r20250609 and the selected APK is 1.0.77-r20260215. The pinned modemband recipe reports 1.0.31-r20260215 and the selected APK is 1.0.32-r20260508. Confirm the exact sources and build inputs for those APKs before distributing firmware publicly. The current archive also omits full upstream OpenWrt and package sources. SDK feed updates can move independently of the pinned recipes.

New candidates build 3ginfo-lite, modemband and Argon from the pinned source commits. Their snapshots, the atcommands source, the collectd recipe and its source tarball are included in `sdk-source.tar.gz`. Feed revisions are recorded in that archive where available. The earlier APK mismatch still applies to RC9. Full OpenWrt dependency source coverage and license notices require review before release clearance.

The release workflow requires an approved review record for the exact build commit in `config/release-clearance.json`. Keep the status pending until a maintainer has reviewed the full package inventory, licenses, notices and corresponding-source delivery. Record the review in a nonempty document under `docs/` and reference it in the clearance file on the release workflow branch.

## 3. Source Requests

### RC14 source review

The [RC14 inventory](docs/RC14_LICENSE_INVENTORY.md) covers all 199 image packages. The pinned-source collection includes recipe snapshots and upstream archives verified by SHA-256. Binary provenance, component notices and redistribution terms still require review. See [Package Distribution](docs/PACKAGE_DISTRIBUTION.md) for the release and GHCR process.

If any archived upstream source tarballs are required for compliance verification alongside an official CeylonWRT release, open an issue at https://github.com/MadhukaH/CeylonWRT/issues referencing the exact release tag and `build-info.json`.
