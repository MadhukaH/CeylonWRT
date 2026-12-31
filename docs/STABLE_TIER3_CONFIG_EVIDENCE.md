# Stable Candidate Tier 3 Build Configuration & Object Evidence (Phase 73)

- **Candidate Firmware Build:** GitHub Actions Run `52917964525` (`commit 7535470531997c8b42a291140c1c81e86fc1309c`, Firmware SHA-256 `1a50bc6631a2359012f56af848d1b343fd1b6142acd180c0e9e43b296b02c6f7`)
- **Read-Only Evidence Capture Workflow:** `.github/workflows/capture-tier3-evidence.yml` + `scripts/capture-tier3-evidence.py`
- **Successful Evidence Run ID:** **`52927054466`** (`commit 097a410fc01d553981b58a1703ec39580cc1da69`, Artifact `tier3-evidence-52917964525-52927054466`, 90-day retention)
- **Integrity Verification:** **`45 / 45`** files verified against `TIER3-EVIDENCE.sha256` with **`0`** mismatches.

---

## 1. Provenance Classification (Original Upstream vs. Reconstructed)

To prevent conflating reconstructed configurations with original OpenWrt buildbot files, every Tier 3 artifact is strictly classified below:

| Evidence Item | Classification | Verification Result | Exact Artifact / Hash |
| :--- | :--- | :--- | :--- |
| Target `sha256sums` + `sha256sums.asc` | **Original Upstream GPG-Signed** | `VALIDSIG 92C561DE55AE6552F3C736B82B0151090606D1D9` (primary `8A8BC12F46B836C0F9CDB36F1D53D1877742E911`) | `b75b2d5562e69740abadc5c4d105cdd565aad7e1e366bd87b9ee20cffaee5e47` |
| `config.buildinfo` / `feeds.buildinfo` / `version.buildinfo` | **Original Upstream GPG-Signed** | SHA-256 matched against signed `sha256sums` | `aeebfbbf...` / `4b47151d...` / `2a5c8e48...` |
| Final Kernel `.config` (`6.12.122`) | **Original Upstream GPG-Signed** (recovered from sibling `kmod-ikconfig-6.12.122-r1.apk`) | `2,387` symbols extracted from GPG-verified `configs.ko` `IKCFG_ST..IKCFG_ED` payload | `b3c760784eb4bf5ef6487174d176b3b0b13cababbc031900458adea710a3e27d` |
| Kernel Pre-Kconfig `.config.set` & `vermagic` | **Reconstructed (Bit-Exact `vermagic` Verified)** | Reconstructed via OpenWrt `be3d18fc70` `kconfig.pl` + `package-metadata.pl` from signed `config.buildinfo`. Calculated `vermagic` = **`056a353a2942e6b1168b526f60e3c1e1`** — **EXACT MATCH** to upstream kernel `vermagic`! (`2,354` symbols; `2,114` shared with `ikconfig`, only `19` expected Kconfig dependency-promotion deltas.) | `e97a1b0cc6409a108229d9900028469a8895918cd9d59f03905a11c89fc2ad8a` |
| BusyBox Expanded `.config` (`1.37.0-r8`) | **Reconstructed** | Expanded from signed `config.buildinfo` via `make defconfig` + `package/utils/busybox/Makefile` `CONFIG_BUSYBOX_DEFAULT_*` rule (`1,084` lines, `264` enabled applets/features). Note: not directly extracted from BusyBox binary (`bbconfig` disabled upstream). | `ad68498dbe158a996af7e0d50b46f6ed7b826dd90175ec3155aea59329f9d4e3` |
| Wireless Backports (`kmod-cfg80211`, `kmod-mac80211`) | **Upstream Patch Series + Reconstructed Makefile Rules** | Exact **`207`** patches across 13 ordered directories (`build`, `subsys`, `ath*`, `rt2x00`, `mt7601u`, `mwl`, `brcm`, `rtl`) hashed in `applied-patch-series.json` + exact `package/kernel/mac80211/Makefile` captured. Note: standalone `allnoconfig` `.config` was **not** reproduced in isolation (CPTCFG macro expansion requires full kernel target context); recorded honestly as `allnoconfig_reproduced: false`. | `applied-patch-series.json` (`207` hashes) |
| `wpad-basic-mbedtls` Merged Config (`hostapd` / `wpa_supplicant`) | **Reconstructed** | Evaluated `BUILD_VARIANT=wpad-basic-mbedtls` against OpenWrt `be3d18fc70` `hostapd/Makefile` confirming `CONFIG_TLS=mbedtls`, plus `hostapd-basic.config`, `wpa_supplicant-basic.config`, `DRIVER_MAKEOPTS`, and all **`74`** applied hostapd patches hashed. | `b9484ac284e117e764c635c2979396204bfb946ba14739328478c205c91baefd` |
| GCC `14.3.0` Runtime (`libgcc1`, `libatomic1`) | **Original Upstream Official SDK Toolchain Evidence** | Exact `gcc -v` configure command (`OpenWrt GCC 14.3.0 r33553-be3d18fc70`), exact archive object inventories: `libgcc.a` (`276` units), `libgcc_eh.a` (`5` units), `libatomic.a` (`54` units), `readelf -d`, and SHA-256 comparison of unstripped SDK vs stripped ROM `lib/libgcc_s.so.1` & `lib/libatomic.so.1.2.0`. | `gcc-runtime/*` (`7` evidence files) |
| `util-linux` `flock` (`2.41.5-r1`) Compiled Objects | **CI SDK Build + Exact Meson Map** | SDK compile succeeded (`rc=0`), directly logging `flock.p/lib_monotonic.c.o`, `flock.p/lib_timer.c.o`, `flock.p/sys-utils_flock.c.o`, `apk mkpkg` (`license:MIT`), ROM `readelf -d` (`libgcc_s.so.1`, `libc.so`), and full `libcommon` (`18` units) mapped from `lib/meson.build`. | `flock-util-linux/*` |
| `collectd` (`5.12.3-r1`) Compiled Objects & Library Maps | **CI SDK Build + Exact `Makefile.am` + ROM `readelf -d`** | SDK compile succeeded (`rc=0`); ROM `readelf -d` captured for `/usr/sbin/collectd` and all 8 plugin `.so` files (`cpu`, `interface`, `iwinfo`, `load`, `memory`, `network`, `rrdtool`, `uptime`); every daemon & plugin `.c` unit mapped to its license header (`docs/STABLE_TIER2_LICENSING_REVIEW.md`). | `collectd/*` |
| `ttyd-1.7.7` Frontend (`src/html.h`) Reproducibility | **Independent Build Reproducibility Test** | **`frontend_rebuild_succeeded: true`** from upstream `ttyd-1.7.7/html/` (`package.json`, `yarn.lock`, `zmodem.js` patch) producing `rebuilt-index.html` (`96483fad...`) and gzipped `html.h` (`f2d96f05...`). **Honest Non-Match Disclosure:** `exact_byte_match: false` vs upstream `src/html.h` (`90ba5c90...`, `191,356` bytes) due to expected webpack/Node/gzip timestamp & build-tool metadata differences. Proves full rebuildability from included human-readable source. | `ttyd-frontend/*` |

---

## 2. Phase 72 Regression Proof — Live MIPS `qemu-mipsel` RRDTool Graph Render

As part of Run `52927054466`, the actual compiled MIPS (`mipsel_24kc`) `/usr/bin/rrdtool` and `/usr/lib/librrd.so.0.0.0` (`322,943` bytes, `0` Lucida / `0` Skarvada symbols, `5/5` X.Org `font-misc-misc-1.1.3` Public Domain bitmap fonts) extracted directly from the Phase 72 firmware `.bin` (`1a50bc6631a2...`) were executed under `qemu-mipsel`:

- **Commands Executed:** `rrdtool create` -> `19x rrdtool update` -> `rrdtool graph --imgformat PNG --title "CeylonWRT Phase 72 RRDTool Public Domain Font Test" --vertical-label "Load %" ...`
- **Result:** **`PASS`** — rendered valid PNG (`492x175` px, `3,241` bytes, SHA-256 `cc220e819c7db7b6958dff780269986df5959998508541a5807143e924254c89`).
- **Visual Verification:** Independently inspected rendered PNG confirming legible title, rotated Y-axis label (`Load %`), X/Y grid ticks (`22:15..22:30`, `20..60`), line plot, GPRINT summary (`CPU Load Avg 32.0%`), and right-margin rotated watermark (`RRDTOOL / TOBI OETIKER`).

---

## 3. Remaining Tier 3 Technical Disclosure (Honest Limitations)

1. **Backports `allnoconfig` Isolation:** While all `207` exact applied OpenWrt `mac80211`/`cfg80211` patches and `package/kernel/mac80211/Makefile` are captured and hashed, the standalone `allnoconfig` `.config` expansion requires OpenWrt's full kernel-module package-selection macro environment (`Package/kmod-*`) and is therefore recorded as **not reproduced in isolation** (rather than fabricating a partial `.config`). The exact OpenWrt source tree (`be3d18fc70`), signed `config.buildinfo`, and `207` patches are preserved in full inside the corresponding source bundle so any recipient can reproduce `kmod-cfg80211` and `kmod-mac80211` directly.
2. **BusyBox Binary Introspection:** Upstream OpenWrt disables `CONFIG_BBCONFIG`, so the BusyBox `.config` is **reconstructed** deterministically from signed `config.buildinfo` + `make defconfig` rather than extracted from `/bin/busybox`.
3. **`ttyd` `html.h` Non-Bit-Identical Rebuild:** Upstream `src/html.h` is rebuilt cleanly from `html/` source (`frontend_rebuild_succeeded: true`), confirming complete source usability, though gzip/webpack output differs byte-for-byte from the upstream pre-generated `src/html.h` header.
