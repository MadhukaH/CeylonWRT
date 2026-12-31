# Stable Candidate `cgi-io` Rights Review — HOLD

- **Status:** **`HOLD`** (Not approved for CeylonWRT v1.0.0 Stable Release)
- **Package:** `cgi-io` `2026.07.21~31cb3c89-r1` (`mipsel_24kc`, OpenWrt `25.12.7` signed `packages` feed)
- **APK SHA-256:** `36914087d50bca7c8f1ace4ef14f3c42a5c23940d8b7233757fb5f95bf168e5b`
- **Upstream Source Revision:** `openwrt/cgi-io` `31cb3c89f02d918d7f17bf62a80c852fc38a1ca1`
- **Upstream Archive SHA-256 (`PKG_MIRROR_HASH`):** `ecb2ce93b5f62d9fa35ca2b514faa5ef14e462d782bc1dd0de0e4b2ecabcec71`
- **Notice File:** `licenses/cgi-io-notices.txt` (preserves ISC `main.c` notice and MIT `multipart_parser.c/.h` notice)

> **Important:** The prior conditional pre-release determination in
> `docs/RC21_CGI_IO_AUDIT.md` covered RC21 only and is **not** automatically
> inherited by the v1.0.0 Stable Release candidate.

## 1. Independent Evidence Re-Verification (2026-12-31)

1. **Upstream GitHub Status:**
   - `openwrt/packages` issue `#31846` (*"cgi-io: clarify file licensing and 25.12.6 package source reference"*) remains **OPEN** (last updated `2026-12-19T08:57:42Z`, 3 comments). Commenters (`hnyman`) noted that the Makefile header declares `GPLv2` for packaging files while `PKG_LICENSE:=GPL-2.0-or-later` describes the upstream package, and tagged `@hauke`, `@jow-`, `@blogic`, `@ynezz` for confirmation. No author reply has been posted.
   - `openwrt/packages` PR `#31853` (*"cgi-io: clarify package license"*) remains **OPEN / UNMERGED** (last updated `2026-12-20T05:28:38Z`).
   - `openwrt/cgi-io` `master` HEAD remains `31cb3c89f0` (`2026-07-19`); no root `LICENSE` file or file-level license headers on `util.c` / `util.h` have been committed.

2. **Compiled Source Units (`CMakeLists.txt`):**
   - `main.c`: Explicit **ISC** header (`Copyright (c) 2013 Jo-Philipp Wich`).
   - `multipart_parser.c` / `multipart_parser.h`: Explicit **MIT** header (`Copyright (c) 2012 Igor Afonov`, derived from Felix Geisendorfer's `node-formidable`).
   - `util.c` & `util.h`: Compiled into static library `cgi-lib` linked into `/usr/libexec/cgi-io`. **No per-file license header.** Commit `6b0615b7` (Petr Stetiar, 2020-10-11) refactored utility functions out of ISC-licensed `main.c` into `util.c` and created `util.h`; later commits (`ed8ce0d5`, `09f9ac50`, `31cb3c89`) added edits by Petr Stetiar and Hauke Mehrtens. All 43 repository commits include `Signed-off-by` (DCO) trailers.
   - `net/cgi-io/Makefile`: Declares `PKG_LICENSE:=GPL-2.0-or-later` consistently across 31 historical revisions (initially `GPL-2.0+` from 2015, SPDX-normalized in 2019), including direct recipe updates by both Petr Stetiar (`08be3279`, `351e4e01`) and Hauke Mehrtens (`f36e3e98`).

3. **Dependency Impact:**
   - `luci-base` directly depends on `cgi-io` for authenticated file upload, backup download, and sysupgrade image upload in LuCI. Removing `cgi-io` would break core LuCI administration features.

## 2. Outstanding Rights Gap

While package-level metadata (`GPL-2.0-or-later`), contributor/maintainer overlap
(Stetiar and Mehrtens updating the `GPL-2.0-or-later` recipe to their own commits),
DCO trailers, and `main.c` ISC lineage provide strong circumstantial evidence of
intended open-source redistribution under `GPL-2.0-or-later` (with ISC and MIT
notices preserved), **no express file-level or repository-level license text covers
the newly authored portions of `util.c`, `util.h`, or `CMakeLists.txt`**.

A downstream maintainer cannot manufacture missing third-party copyright grants.

## 3. Required Maintainer / External Resolution Paths

Keep `cgi-io` on **`HOLD`** until one of the following is recorded for the exact
final v1.0.0 firmware candidate:

1. **Upstream Clarification (Preferred):** Written confirmation or merged license
   commit from the upstream `openwrt/cgi-io` authors (`@jow-`, `@hauke`, `@ynezz`,
   `@blogic`) via `openwrt/packages#31846` / `#31853` or `openwrt/cgi-io`.
2. **Qualified Legal Review & Explicit Maintainer Determination:** A documented,
   stable-specific legal assessment or explicit maintainer risk-acceptance record
   for the exact final v1.0.0 image SHA-256, distributing unmodified OpenWrt `cgi-io`
   under `GPL-2.0-or-later` (choosing GPLv2) with:
   - Full `licenses/cgi-io-notices.txt` (ISC + MIT notices) retained with all copies;
   - Complete corresponding source (`cgi-io-2026.07.21~31cb3c89.tar.zst`, recipe,
     build scripts) distributed alongside binaries;
   - Explicit disclosure of the upstream provenance record.
