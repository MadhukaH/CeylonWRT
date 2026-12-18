# CeylonWRT — Upstream Compatibility Patches

All modifications to third-party packages are maintained as explicit unified source patches rather than blind full-file replacements. `scripts/apply-patches.sh` validates upstream hashes and fails safely (`patch --fuzz=0`) if an upstream file changes unexpectedly.

## Build integration status (verified against the scripts, 2026-12-18)

The inventory below is the original per-patch record; two details have moved on since it was written:

- **Package sources.** `luci-app-3ginfo-lite`, `luci-app-modemband` and the Argon packages are now built by the OpenWrt SDK from the pinned commits in `config/third-party.lock` (`scripts/build-sdk-packages.sh`); they are no longer the pre-built `4IceG/Modem-extras-apk` packages. `scripts/apply-patches.sh` extracts files from those SDK-built `.apk` files, so the build pins `3ginfo.sh` at SHA-256 `def07bcd95ba5b0bc70f5bab2135c4438554865f19c6bef3a1187d17cfcd55ec` before and `198d04ad5ec45ade4788e107d1659ffb2ec02695ceca736ffe0c427447988863` after patch A. The older hashes quoted in section A describe the earlier upstream APK.
- **Which patch files the build uses.** Patch A (`001-flock-sms-tool.patch`) and patch E are applied with `patch --fuzz=0` by `scripts/apply-patches.sh`; patch C is applied by `scripts/build-sdk-packages.sh`. Patch B (`002-safe-modemdefine-uci.patch`) is **not** referenced by any script: the same intent (guarding `uci.load('modemdefine')` in `3gdetail.js`) is implemented as an in-place replacement inside `scripts/apply-patches.sh`, which fails the build if the expected text is missing. The `.patch` file is kept as documentation of the change.

## Patch Inventory

### A. `luci-app-3ginfo-lite` — `001-flock-sms-tool.patch`
- **Original Source Version:** `1.0.77-r20260215` (`4IceG/Modem-extras-apk`, commit `2e49ffffb6649f1b66d7a2d74161a375eec89e0d`)
- **Upstream File:** `/usr/share/3ginfo-lite/3ginfo.sh`
- **Original File SHA-256:** `73d61f5201ff54063b8fde50f5ca651e18b9b7c9256de82a53fd6f52a3f46bf4`
- **Patched File SHA-256 (Verified Exact Match to Phase A Live Reference):** `219789770b0aa3f129b94b2a9d747f74f8d55b74c43e78952a0d9da8f336f66e`
- **Defect Description:** Top-level `sms_tool` calls run without mutual exclusion against `modem-leds-monitor`, `modemband-restore`, and `modem-watchdog`, causing intermittent AT URC collisions on `/dev/ttyUSB3`.
- **Applied Change:** Wraps the three top-level `sms_tool` invocations with `timeout 8 flock -x /var/lock/lt72a-at.lock`.
- **Validation Status:** `PASS` (verified byte-for-byte against Phase A reference SHA-256; patch dry-run verified).

### B. `luci-app-3ginfo-lite` — `002-safe-modemdefine-uci.patch`
- **Original Source Version:** `4IceG/luci-app-3ginfo-lite` (`main` commit `060026c1c7f25876e930638ab82f4e8fa85112f4`, also verified present in `1.0.77-r20260215.apk`)
- **Upstream File:** `htdocs/luci-static/resources/view/modem/3gdetail.js`
- **Original Unminified File SHA-256:** `f5c524eec40149a9d4020608ec4e6b468f6e8e6e2c1b6c64accc6751eea19d3b`
- **Defect Description:** Calls `uci.load('modemdefine')` unconditionally without error handling even when the optional `modemdefine` package is not installed, causing an unhandled RPC rejection in LuCI.
- **Applied Change:** Wraps `uci.load('modemdefine')` calls in `L.resolveDefault(uci.load('modemdefine'), null)`.
- **Validation Status:** `PASS` (source patch dry-run verified; runtime LuCI check on 25.12.6 `NOT TESTED`).

### C. `luci-app-atcommands` — `001-fix-json-syntax-and-order.patch`
- **Original Source Version:** `4IceG/luci-app-atcommands` (`1.0.9`, commit `5bc400c523c9331b19761d3ef95624e244161eb3`)
- **Upstream Files:**
  - `luci-app-atcommands/root/usr/share/luci/menu.d/luci-app-atcommands.json` (SHA-256 `3f953e4d3dc2e84be9b30aa480b3c82852b733ed6b4ac0f9df2a725663e0b16c`)
  - `luci-app-atcommands/root/usr/share/rpcd/acl.d/luci-app-atcommands.json` (SHA-256 `1fbc5b489fd1f79499b8210c985d62b8af40d4bd0dbcb6b712247eb62c28e2c9`)
- **Defect Description:** Both files contain strict RFC 8259 trailing commas (`},` in `menu.d` and `"write" ],` in `acl.d`), breaking LuCI menu indexing and `rpcd` ACL loading.
- **Applied Change:** Removes both invalid trailing commas and sets menu order to `20` under `Modem`. Applied during native OpenWrt `25.12.6` SDK compilation.
- **Validation Status:** `PASS` (patch dry-run + strict `JSON.parse` validation passed).

### D. `luci-mod-dashboard` — No Legacy Patch Applied on OpenWrt 25.12.6
- **Upstream Source:** `openwrt/luci` branch `openwrt-25.12` (`modules/luci-mod-dashboard/htdocs/luci-static/resources/view/dashboard/index.js`)
- **Assessment:** OpenWrt `25.12` rewrote `luci-mod-dashboard` using `view.dashboard.lib.widgets` with `order: 1` at `admin/dashboard`. Overwriting it with the legacy `24.10.8` `index.js` redirect patch would break the `25.12.6` dashboard widget engine.
- **Status:** Intentionally unpatched for `25.12.6`; post-login landing behavior on `/cgi-bin/luci/` will be verified on real hardware in Phase G.

### E. `luci-app-modemband` — `001-lte-only-menu.patch`
- **Original Source Version:** `4IceG/luci-app-modemband` (`1.0.32-r20260508`, commit `9d2477269726be7b40f4b9f526f1ca25c6b748ff`)
- **Upstream File:** `/usr/share/luci/menu.d/luci-app-modemband.json`
- **Original File SHA-256:** `90edac4e76dca69cef70ab384a4c85daaee06ea56ea600b7ba8f4ad2bf926dee`
- **Defect / Motivation:** Displays unused 5G SA/NSA and external update tabs on the LTE-only TOZED LT72-A hardware.
- **Applied Change:** Retains LTE Band Selection and Configuration cleanly at `order: 30` under `Modem`. Core bitmask decoding and zero-mask protection are implemented in `files/usr/share/modemband/17824055`.
- **Validation Status:** `PASS` (patch dry-run + strict JSON validation passed).
