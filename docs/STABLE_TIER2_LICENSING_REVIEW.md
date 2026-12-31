# Stable Candidate Tier 2 Individual Licensing Review (Phase 73)

- **Candidate Build:** GitHub Actions Run `52917964525` (`commit 7535470531997c8b42a291140c1c81e86fc1309c`, Firmware SHA-256 `1a50bc6631a2359012f56af848d1b343fd1b6142acd180c0e9e43b296b02c6f7`)
- **Supporting CI Evidence Run:** GitHub Actions Run `52927054466` (`capture-tier3-evidence.yml`, `45/45` `TIER3-EVIDENCE.sha256` verified)
- **Scope:** Individual source-level licensing audit of all 9 Tier 2 package families (`sms-tool`, `mtd`, `collectd` + 8 plugins, `flock`, `firewall4`, `libnl-tiny1`, `netifd`, `ubox`, `luci-base`) — 17 binary packages total — alongside cross-reference to `cgi-io` (`docs/STABLE_CGI_IO_REVIEW.md`, making 18 packages in the Phase 73 licensing review scope).
- **Governance Rule:** No unresolved third-party rights or legal compatibility questions are marked `approved` without express evidence or qualified external/maintainer determination.

---

## Summary Matrix (18 Packages in Phase 73 Licensing Scope)

| # | Package(s) | Installed Version | Declared License | Audited Effective License / Findings | Phase 73 Classification |
| :-: | :--- | :--- | :--- | :--- | :--- |
| 1 | `collectd` (+ 8 `collectd-mod-*` plugins = **9 pkgs**) | `5.12.3-r1` (SDK) | `MIT GPL-2.0-or-later` | Daemon & helpers: `MIT` (18/18 `.c` marked); `cpu`/`interface`/`iwinfo`/`load`/`memory`/`rrdtool`/`uptime`: `GPL-2.0-only` (+ `ignorelist.c` `GPL-2.0-or-later`); `network.c`: **`LGPL-2.1-only`** (+ `utils_fbhash.c` `MIT`). Zero unmarked units. | **Resolved (Conditional — preserve `COPYING`, LGPL-2.1, plugin notices & source)** |
| 2 | `flock` (`util-linux`) | `2.41.5-r1` | `MIT` | CI-confirmed direct units: `sys-utils/flock.c` (`MIT`), `lib/monotonic.c` (`Public-Domain`), `lib/timer.c` (`Public-Domain`); `libcommon` (`18` units) audited with zero unmarked files. ROM links only `libgcc_s.so.1`, `libc.so`. | **Resolved (Conditional — preserve `COPYING.MIT`, `Documentation/licenses/*` & source)** |
| 3 | `luci-base` | `26.363.61380~1d5ca2b` | `Apache-2.0` | Root `LICENSE` (`Apache-2.0`) + `NOTICE`; 11 explicit Apache-2.0 files; 21 in-repo JS/ucode files under root `Apache-2.0`; `lemon.c`/`lempar.c` explicit Public Domain; `src/jsmin.c` (Crockford MIT+Good-not-Evil) is **host build tool ONLY**, NOT shipped in ROM. | **Resolved (Conditional — preserve `LICENSE`, `NOTICE` & `luci` source tree)** |
| 4 | `sms-tool` | `2025.08.23~491ffdb0-r1` | `Apache-2.0` | Root `LICENSE-2.0.txt` (`Apache-2.0`) + `pdu.c`/`.h` explicit `Apache-2.0`; `pdu_decoder.c` NOT compiled; `ucs2_to_utf8.c` (46 lines) from Ben Bullock `unicode-c`, whose README explicitly grants **`BSD-3-Clause OR GPL-2.0-or-later OR Artistic`** (choosing `BSD-3-Clause` is Apache-2.0 compatible). | **Resolved (Conditional — preserve `LICENSE-2.0.txt`, Ben Bullock BSD-3-Clause attribution & source)** |
| 5 | `netifd` | `2026.02.26~cbb83a18-r2` | `GPL-2.0` | `40` C files explicit `GPL-2.0`; **`vrf.c` RESOLVED upstream** by sole original author (`Maxim Anisimov`) adding explicit `GPL-2.0-only` header in commit `37c770a6b86d` (PR `#79`, `2026-05-06`). Only 2 shipped shell scripts (`netifd-proto.sh`, `utils.sh`) lack headers (full DCO lineage). | **Conditional (Requires maintainer reliance record on DCO + `PKG_LICENSE:=GPL-2.0` for 2 shell scripts)** |
| 6 | `ubox` | `2025.10.30~6f78fa49-r1` | `GPL-2.0` | `8/10` C files explicit `GPL-2.0` / `LGPL-2.1`. `2` files (`validate/cli.c`, `validate/libvalidate.h`) lack headers but were created in the exact same DCO commit (`0ff5e8917bc3`, `John Crispin`) as explicit `GPL-2.0` `validate/validate.c`. No root `LICENSE` file. | **Conditional (Requires maintainer reliance record on DCO + `PKG_LICENSE:=GPL-2.0`)** |
| 7 | `firewall4` | `2025.03.17~b6e51575-r2` | `ISC` | `18/18` `.uc`/`.sh` files unmarked and no root `LICENSE` file. First-party OpenWrt core project authored/maintained by `Jo-Philipp Wich` declaring `PKG_LICENSE:=ISC` in `Makefile`; all commits carry DCO (`Signed-off-by`). | **Conditional (Requires maintainer reliance record on DCO + `PKG_LICENSE:=ISC`)** |
| 8 | `libnl-tiny1` | `2025.12.02~40493a65-r1` | `LGPL-2.1` | `41/41` files unmarked and no root `LICENSE` file. `38` files derived from LGPL-2.1 `libnl`; `unl.c`/`unl.h` authored by `Felix Fietkau` (`PKG_MAINTAINER`) with DCO trailers under `PKG_LICENSE:=LGPL-2.1`. | **Conditional (Requires maintainer reliance record on `libnl` lineage + DCO + `PKG_LICENSE:=LGPL-2.1`)** |
| 9 | `mtd` | `27` (in-tree OpenWrt) | `GPL-2.0+` | `src/Makefile` confirms `TARGET=ramips` compiles `mtd.o`, `jffs2.o`, `crc32.o` (1986 Gary S. Brown permissive), **`md5.o` (1990 RSA Data Security MD5 license with identification/advertising clause)**, plus `trx.o`, `seama.o`, `tpl_ramips_recoveryflag.o`, `wrg.o`, `linksys_bootcount.o`. | **External Legal / Engineering Determination Required (`RSA-MD5` vs `GPL-2.0+` compatibility)** |
| 10 | `cgi-io` | `2026.07.21~31cb3c89-r1` | `GPL-2.0-or-later` | See `docs/STABLE_CGI_IO_REVIEW.md`. `main.c` (`ISC`), `multipart_parser.c/.h` (`MIT`), `util.c`/`util.h` unmarked; upstream `#31846` & PR `#31853` still `OPEN`. | **`HOLD` (Unresolved third-party rights — blocks Stable Release)** |

---

## Detailed Package-by-Package Findings

### 1. `collectd` and 8 Plugins (`5.12.3-r1`, SDK-Built)
- **Packages Covered (9):** `collectd`, `collectd-mod-cpu`, `collectd-mod-interface`, `collectd-mod-iwinfo`, `collectd-mod-load`, `collectd-mod-memory`, `collectd-mod-network`, `collectd-mod-rrdtool`, `collectd-mod-uptime`.
- **Source & Recipe:** `collectd-5.12.3.tar.bz2` + OpenWrt `packages` feed `utils/collectd/Makefile` + `patches/900-add-iwinfo-plugin.patch` (SDK-built in Run `52917964525`, verified via `sdk-source.tar.gz`).
- **Unit-Level Audit (from `Makefile.am` & ROM `readelf -d` in Run `52927054466`):**
  - `COPYING` states explicitly: daemon files (`src/daemon/`) are **MIT**; plugins are licensed individually per file header.
  - **Daemon (`/usr/sbin/collectd`):** All 15 compiled `src/daemon/*.c` units (`cmd.c`, `collectd.c`, `configfile.c`, `filter_chain.c`, `globals.c`, `plugin.c`, `types_list.c`, `utils_cache.c`, `utils_complain.c`, `utils_random.c`, `utils_subst.c`, `utils_threshold.c`, `utils_time.c`) plus `src/utils/common/common.c` and `src/utils/metadata/meta_data.c` carry explicit **MIT** headers. Dynamic libs: `libz.so.1`, `libgcc_s.so.1`, `libc.so`.
  - **Plugins:**
    - `cpu.so` (`src/cpu.c`): explicit **`GPL-2.0-only`** (`only version 2 of the License is applicable`).
    - `interface.so` (`src/interface.c` + `src/utils/ignorelist/ignorelist.c`): **`GPL-2.0-only`** + `GPL-2.0-or-later` -> effective **`GPL-2.0-only`**.
    - `iwinfo.so` (`src/iwinfo.c` from `900-add-iwinfo-plugin.patch`, Copyright 2011 Jo-Philipp Wich + `ignorelist.c` + `libiwinfo.so.20230701`): **`GPL-2.0-only`**.
    - `load.so` (`src/load.c`), `memory.so` (`src/memory.c`), `uptime.so` (`src/uptime.c`): each explicit **`GPL-2.0-only`**.
    - `rrdtool.so` (`src/rrdtool.c` `GPL-2.0-only` + `src/utils/rrdcreate/rrdcreate.c` `MIT` + Phase 72 `librrd.so.0` `GPL-2.0-or-later` with Public Domain X.Org fonts): effective **`GPL-2.0-only`**.
    - `network.so` (`src/network.c` explicit **`LGPL-2.1-only`** + `src/utils_fbhash.c` explicit **`MIT`**): standalone `LGPL-2.1-only AND MIT` (compatible with GPL-2.0-only via LGPL-2.1 §3 if combined).
- **Compliance Obligations:** Preserve `COPYING` (MIT + GPLv2), LGPL-2.1 license text for `network.c`, all file copyright notices, `collectd-5.12.3.tar.bz2`, and all OpenWrt patches (including `900-add-iwinfo-plugin.patch`). Note that OpenWrt's coarse `MIT GPL-2.0-or-later` metadata under-specifies `GPL-2.0-only` and `LGPL-2.1-only`; CeylonWRT's notice index records the exact stricter terms (`MIT AND GPL-2.0-only AND LGPL-2.1-only`).

### 2. `flock` (`util-linux 2.41.5-r1`)
- **Source & Recipe:** `util-linux-2.41.5.tar.xz` (`PKG_HASH:=f586e35d320ff537aab3ffeca37e9ecd482ccbe013590db4429a414d8aa6a728`), OpenWrt `package/utils/util-linux/Makefile` (`LICENSE:=MIT`, `LICENSE_FILES:=Documentation/licenses/COPYING.MIT`).
- **Compiled Object Audit (Run `52927054466` + `meson.build`):**
  - CI Meson build directly logged: `[319] flock.p/lib_monotonic.c.o`, `[320] flock.p/lib_timer.c.o`, `[321] flock.p/sys-utils_flock.c.o`.
  - `sys-utils/flock.c`: explicit `SPDX-License-Identifier: MIT` (`Copyright 2003-2005 H. Peter Anvin`).
  - `lib/monotonic.c` and `lib/timer.c`: explicit **`Public-Domain`**.
  - Static helper archive `libcommon` (`lib/meson.build`, `18` C units): `11` Public-Domain, `2` LGPL-2.1-or-later (`cpuset.c`, `strv.c`), `2` BSD/BSD-3-Clause (`logindefs.c`, `randutils.c`), `3` GPL-2.0-or-later (`exec_shell.c`, `ismounted.c`, `pager.c` — none referenced by `flock.c`). **Zero unmarked units.**
  - ROM ELF `usr/bin/util-linux-flock` `DT_NEEDED`: `libgcc_s.so.1`, `libc.so` only.
- **Compliance Obligations:** Preserve `Documentation/licenses/COPYING.MIT` (and full `Documentation/licenses/*` directory) + `util-linux-2.41.5.tar.xz` corresponding source. **Resolved.**

### 3. `luci-base` (`26.363.61380~1d5ca2b`)
- **Source & Recipe:** `openwrt/luci` commit `1d5ca2b3b30b378cb4147f9c0cb4d827e5bf7473`, `modules/luci-base/Makefile` (`PKG_LICENSE:=Apache-2.0`, `PKG_LICENSE_FILES:=LICENSE NOTICE`).
- **File-Level & Host-Tool Audit:**
  - Root `LICENSE` (`Apache-2.0`) and `NOTICE` (`Copyright 2008 Steven Barth`, `Copyright 2008 Jo-Philipp Wich`, `coxpcall`, `ltn12/luasocket`) are explicitly copied into `$(PKG_BUILD_DIR)` by `Build/Prepare/luci-base`.
  - `11` shipped source files carry explicit `Apache-2.0` headers; `21` JS/ucode files rely on repository root `LICENSE` + `NOTICE`.
  - `src/contrib/lemon.c` and `src/contrib/lempar.c`: explicit Public Domain (`The author disclaims copyright`).
  - `src/jsmin.c` (`Copyright (C) 2002 Douglas Crockford`, MIT + *"The Software shall be used for Good, not Evil"*): **Confirmed host-only build tool** (`Host/Compile` builds `src/jsmin` into `staging_dir/host/bin/jsmin`; never installed into target APK or firmware ROM). Whitespace/comment minification of Apache-2.0 JS files creates no independent copyright claim by `jsmin`.
- **Compliance Obligations:** Preserve `LICENSE`, `NOTICE`, and full `openwrt/luci` tree `1d5ca2b3b30b378cb4147f9c0cb4d827e5bf7473`. **Resolved.**

### 4. `sms-tool` (`2025.08.23~491ffdb0-r1`)
- **Source & Recipe:** `https://github.com/obsy/sms_tool` commit `491ffdb0bfbc170929c1c7e947f5b889865df348` (`sms-tool-2025.08.23~491ffdb0.tar.zst`, `PKG_MIRROR_HASH:=c3dc663923851240ed1c755341626cda34e03f43c14608752e7bb5f879eec486`), `PKG_LICENSE:=Apache-2.0`, `PKG_LICENSE_FILES:=LICENSE-2.0.txt`.
- **Compiled Unit Audit:**
  - `Makefile` compiles and links only `sms_main.c` + `pdu_lib/pdu.c` + `pdu_lib/ucs2_to_utf8.c` (`pdu_decoder.c` is NOT compiled or linked into `/usr/bin/sms_tool`).
  - `pdu_lib/pdu.c` & `pdu.h`: explicit `Apache-2.0` headers.
  - `sms_main.c`: author notice (`2017 - 2024 Cezary Jackiewicz`, `2014 lovewilliam`), governed by root `LICENSE-2.0.txt` (`Apache-2.0`).
  - `pdu_lib/ucs2_to_utf8.c` (46 lines): derived from Ben Bullock's `unicode-c` (`https://github.com/benkasminbullock/unicode-c`, `lemoda.net`). Independent inspection of upstream `unicode-c` `README` (retained in private engineering archive) confirms an explicit triple-license grant (under British spelling `* Licence:`): **`BSD-3-Clause OR GPL-2.0-or-later OR Artistic`**. Relying on the **`BSD-3-Clause`** option is fully compatible with `Apache-2.0`.
- **Compliance Obligations:** Preserve `LICENSE-2.0.txt`, add Ben Bullock `unicode-c` `BSD-3-Clause` attribution notice in CeylonWRT notice index, and include `sms-tool-2025.08.23~491ffdb0.tar.zst`. **Resolved.**

### 5. `netifd` (`2026.02.26~cbb83a18-r2`)
- **Source & Recipe:** `openwrt/netifd` commit `cbb83a1857407a28a63dc09412a1f209195914ef`, `PKG_LICENSE:=GPL-2.0`, `PKG_MAINTAINER:=Felix Fietkau`.
- **Breakthrough Finding (`vrf.c`):** In `cbb83a18`, `vrf.c` lacked a license header. Phase 73 upstream Git inspection verified that **`Maxim Anisimov` (the sole original author of `vrf.c`, commit `d610d68c71b8`, `2024-10-31`) explicitly added the standard `GPL-2.0-only` header** in commit `37c770a6b86d6840b50694f294f9dba9fbd8b58f` (`openwrt/netifd` PR `#79`, `2026-05-06`, with `Felix Fietkau` co-author credit and `Robert Marko` sign-off). This directly confirms express `GPL-2.0-only` author intent for `vrf.c`.
- **Remaining Unmarked Shipped Files:** `40` C files carry explicit `GPL-2.0` headers. `examples/*` are NOT installed in ROM. Only 2 installed shell scripts (`scripts/netifd-proto.sh` and `scripts/utils.sh`, copied to `/lib/netifd/`) lack per-file license headers; both have uninterrupted `Signed-off-by` DCO history by OpenWrt maintainers (`Felix Fietkau`, `Hans Dedecker`, `John Crispin`, `Andy Chiang`) under `PKG_LICENSE:=GPL-2.0`.
- **Determination Required:** Maintainer record accepting OpenWrt DCO + `PKG_LICENSE:=GPL-2.0` governance for the 2 shell scripts while preserving full `netifd` source and GPLv2 text.

### 6. `ubox` (`2025.10.30~6f78fa49-r1`)
- **Source & Recipe:** `openwrt/ubox` commit `6f78fa496bf36c55864a41e353df7d13f04b1077`, `PKG_LICENSE:=GPL-2.0`, `PKG_MAINTAINER:=John Crispin`.
- **File Audit:** `8/10` C files carry explicit `GPL-2.0` / `LGPL-2.1` headers (`kmodloader.c`, `log/logd.c`, `log/logread.c`, `validate/validate.c`, etc.). Only `validate/cli.c` (compiled into `/sbin/validate_data`) and `validate/libvalidate.h` lack per-file headers. Upstream Git history confirms both were added by `John Crispin` in the exact same initial DCO commit (`0ff5e8917bc3`, `2013-11-14`) alongside explicit `GPL-2.0` `validate/validate.c`, with maintenance commits by `Jo-Philipp Wich`, `Luka Perkov`, and `Rosen Penev`.
- **Determination Required:** Maintainer record accepting OpenWrt DCO + `PKG_LICENSE:=GPL-2.0` governance for `validate/cli.c` & `validate/libvalidate.h` (no root `LICENSE` file in `openwrt/ubox`).

### 7. `firewall4` (`2025.03.17~b6e51575-r2`)
- **Source & Recipe:** `openwrt/firewall4` commit `b6e5157527d361f99ad52eaa6da273cb0f2dfd59`, `PKG_LICENSE:=ISC`, `PKG_MAINTAINER:=Jo-Philipp Wich`.
- **File Audit:** All `18` `.uc`/`.sh` files are unmarked and the repository lacks a root `LICENSE` file. However, `firewall4` is a first-party OpenWrt core project written by `Jo-Philipp Wich`, who personally authored `package/network/config/firewall4/Makefile` declaring `PKG_LICENSE:=ISC`, and every commit carries `Signed-off-by` (DCO) trailers (`Jo-Philipp Wich`, `Julius Bairaktaris`, `Robert Marko`).
- **Determination Required:** Maintainer record accepting OpenWrt package-level `PKG_LICENSE:=ISC` + DCO provenance (or upstream `LICENSE` file addition).

### 8. `libnl-tiny1` (`2025.12.02~40493a65-r1`)
- **Source & Recipe:** `openwrt/libnl-tiny` commit `40493a655d8caa2ccf5206dde1e733abe2920432`, `PKG_LICENSE:=LGPL-2.1`, `PKG_MAINTAINER:=Felix Fietkau`.
- **File Audit:** All `41` files lack per-file headers and the repository lacks a root `LICENSE` file. `38` files originate from upstream `libnl` (`LGPL-2.1`); `unl.c` and `include/unl.h` were written by `Felix Fietkau` (`PKG_MAINTAINER`) and refactored into the standalone repo by `Petr Stetiar` (`5b350e42d1fd`, `c291088f631d`, all `Signed-off-by`) under `PKG_LICENSE:=LGPL-2.1`.
- **Determination Required:** Maintainer record accepting `libnl` LGPL-2.1 lineage + DCO + `PKG_LICENSE:=LGPL-2.1` (and preserving LGPL-2.1 text + complete source).

### 9. `mtd` (`27`, OpenWrt In-Tree `package/system/mtd`)
- **Source & Recipe:** `openwrt` `446ac3d79a80a3c0097c1e357f45537c3b095c2d` (`package/system/mtd/`), `PKG_LICENSE:=GPL-2.0+`.
- **Compiled Units on `ramips/mt7621` (`src/Makefile`):**
  - `obj = mtd.o jffs2.o crc32.o md5.o`
  - `obj.ramips = trx.o seama.o md5.o tpl_ramips_recoveryflag.o wrg.o md5.o linksys_bootcount.o`
  - `LDFLAGS += -lubox`
- **CRITICAL FINDING — `src/md5.c` & `src/md5.h` (RSA Data Security 1990 MD5 License):**
  - Unlike architectures that omit `md5.o`, `TARGET=ramips` **unconditionally compiles and links `md5.o`** into `/sbin/mtd`.
  - `src/md5.c` and `src/md5.h` carry the 1990 RSA Data Security, Inc. MD5 license (*"provided that it is identified as the 'RSA Data Security, Inc. MD5 Message-Digest Algorithm' in all material mentioning or referencing this software or this function"*).
  - Under FSF legal analysis, this mandatory identification/advertising requirement imposes a further restriction incompatible with GPL Section 6 (`GPL-2.0+`).
  - Meanwhile, `src/crc32.c` (`1986 Gary S. Brown`, *"use... as desired without restriction"*) is permissive and GPL-compatible; `10` files are explicit `GPL-2.0+` and `1` is `LGPL`.
- **Required External / Owner Decision (Two Lawful Paths):**
  1. **Engineering Remediation (Cleanest Long-Term Fix, if rebuilding before Stable):** Replace `src/md5.c` / `src/md5.h` in an SDK-built `mtd` package with a clean Public Domain MD5 implementation (or `libubox`'s own `<libubox/md5.h>`, since `mtd` ALREADY links `-lubox`!) — completely eliminating the RSA-MD5 clause.
  2. **Qualified Legal Counsel Determination:** Retain unmodified OpenWrt `mtd`, preserve the RSA Data Security MD5 identification notice verbatim in all CeylonWRT notices/documentation, and record a qualified legal opinion on RFC 1321 `md5.c` compatibility in OpenWrt `mtd`.
