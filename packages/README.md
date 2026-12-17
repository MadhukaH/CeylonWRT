# Packages, Verification Keys & Custom OpenWrt Recipes

This repository does **not** commit binary `.apk` or `.ipk` archives directly to Git. It stores:

1. **`packages/techdisk-lte-band-manager/`** — Independent clean-room `GPL-2.0-only` OpenWrt package (`PROVIDES:=modemband`) compiled natively to `.apk` via the matching OpenWrt `25.12.6` SDK. Replaces `obsy/modemband` to eliminate license ambiguity while remaining 100% compatible with MIT-licensed `luci-app-modemband`.
2. **`packages/keys/openwrt-25.12-release.asc`** — Official OpenWrt `25.12` Build System (Nitrokey3) OpenPGP public signing key (`8A8BC12F46B836C0F9CDB36F1D53D1877742E911`, subkey `92C561DE55AE6552F3C736B82B0151090606D1D9`) used by `scripts/fetch-openwrt.sh` to cryptographically verify `sha256sums.asc`.

During cloud or Linux CLI builds:
- Official OpenWrt `25.12.6` ImageBuilder & SDK archives are verified via OpenPGP `VALIDSIG` + pinned SHA-256.
- Matching OpenWrt `25.12.6` SDK compiles `techdisk-lte-band-manager`, patched `luci-app-atcommands`, and `collectd` (selected 8 lightweight plugins without broken `mqtt`) into native `mipsel_24kc` / `noarch` APKv3 packages.
- Pinned third-party native `.apk` releases (`luci-theme-argon v3.2.2`, `luci-app-argon-config v3.2.2`, `luci-app-3ginfo-lite`, `luci-app-modemband`) are SHA-256 verified, checked for `ADBd` APKv3 magic, and indexed into ImageBuilder's signed `packages/packages.adb` with `CONFIG_SIGNATURE_CHECK=y`.
