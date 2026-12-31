# Stable Candidate `cgi-io` Rights Review — HOLD

- **Status:** **`HOLD`** (Not approved for CeylonWRT v1.0.0 Stable Release)
- **Candidate Build:** GitHub Actions Run `52917964525` (`commit 7535470531997c8b42a291140c1c81e86fc1309c`, Firmware SHA-256 `1a50bc6631a2359012f56af848d1b343fd1b6142acd180c0e9e43b296b02c6f7`)
- **Package:** `cgi-io` `2026.07.21~31cb3c89-r1` (`mipsel_24kc`, OpenWrt `25.12.7` signed `packages` feed)
- **APK SHA-256:** `36914087d50bca7c8f1ace4ef14f3c42a5c23940d8b7233757fb5f95bf168e5b`
- **Upstream Source Revision:** `openwrt/cgi-io` `31cb3c89f02d918d7f17bf62a80c852fc38a1ca1`
- **Upstream Archive SHA-256 (`PKG_MIRROR_HASH`):** `ecb2ce93b5f62d9fa35ca2b514faa5ef14e462d782bc1dd0de0e4b2ecabcec71`
- **Preserved Notice File:** `licenses/cgi-io-notices.txt` (SHA-256 `25ae70c8fc2c80b298136cb57849df5fcbddf7e25df88e48809b41175a88f84e`, preserving ISC `main.c`, MIT `multipart_parser.c/.h`, and GPL package recipe references)

> **Non-Inheritance Rule:** The prior conditional pre-release determination in
> `docs/RC21_CGI_IO_AUDIT.md` covered RC21 only and is **never** automatically
> inherited by the v1.0.0 Stable Release candidate.
>
> **Copyright Governance Principle:** Maintainer risk acceptance is **not** a
> substitute for a missing third-party copyright license. A downstream project
> cannot grant itself permission over third-party code where express license
> terms cannot be established.

## 1. Phase 73 Live Upstream Verification (2026-12-31)

1. **`openwrt/packages` Issue `#31846`:**
   - Title: *"cgi-io: clarify file licensing and 25.12.6 package source reference"*
   - State: **`OPEN`** (opened `2026-12-18T10:33:18Z`, last updated `2026-12-19T08:57:42Z`, 3 comments).
   - Summary of comments: `brada4` and `zpc0` confirmed the two-repo source lookup (`31cb3c89` in `openwrt/cgi-io`); `hnyman` confirmed that `net/cgi-io/Makefile` has both a local packaging header (`GPLv2`) and `PKG_LICENSE:=GPL-2.0-or-later` describing upstream contents, and tagged `@hauke`, `@jow-`, `@blogic`, `@ynezz` for express confirmation. No upstream author has replied as of `2026-12-31`.
2. **`openwrt/packages` Pull Request `#31853`:**
   - Title: *"cgi-io: clarify package license"* (opened by `zpc0` on `2026-12-19T07:46:18Z`, last updated `2026-12-20T05:28:38Z`, 1 comment).
   - State: **`OPEN` / `merged: false`**. Not merged or approved by an upstream maintainer.
3. **`openwrt/cgi-io` Repository (`master`):**
   - HEAD remains `31cb3c89f02d918d7f17bf62a80c852fc38a1ca1` (`2026-07-19`). No root `LICENSE` file and no file-level license headers on `util.c`, `util.h`, or `CMakeLists.txt` have been added.

## 2. File-by-File Source & Notice Provenance

`CMakeLists.txt` compiles a static library `cgi-lib` (`util.c`, `multipart_parser.c`) and links it with `main.c` into `/usr/libexec/cgi-io`:

| Source File | Express Header / Notice | Copyright / Lineage Evidence | Rights Status |
| :--- | :--- | :--- | :--- |
| `main.c` | **ISC** (explicit header) | `Copyright (c) 2013 Jo-Philipp Wich` | Clear (ISC) |
| `multipart_parser.c`, `multipart_parser.h` | **MIT** (explicit header) | `Copyright (c) 2012 Igor Afonov` (derived from `node-formidable`) | Clear (MIT) |
| `util.c`, `util.h` | **None** | Commit `6b0615b7` (Petr Stetiar, `2020-10-11`) extracted functions from ISC `main.c` into `util.c` and created `util.h`; later commits (`ed8ce0d5`, `09f9ac50`, `31cb3c89`) by Petr Stetiar and Hauke Mehrtens. All 43 repo commits carry `Signed-off-by` (DCO). Both Stetiar (`08be3279`, `351e4e01`) and Mehrtens (`f36e3e98`) updated `net/cgi-io/Makefile` declaring `PKG_LICENSE:=GPL-2.0-or-later`. | **Unresolved express file grant** |
| `CMakeLists.txt` | **None** | Build script; OpenWrt package recipe declares `PKG_LICENSE:=GPL-2.0-or-later`. | Unmarked build file |
| `net/cgi-io/Makefile` (OpenWrt packages feed) | Header `GPLv2` + `PKG_LICENSE:=GPL-2.0-or-later` | Consistent across 31 historical revisions (`GPL-2.0+` since 2015, SPDX-normalized 2019). | Clear for recipe; circumstantial for upstream `util.c/.h` |

## 3. Dependency & Functional Impact

- `luci-base` directly depends on `cgi-io` (`/usr/libexec/cgi-io`) for LuCI authenticated file upload (`cgi-upload`), configuration backup download (`cgi-backup`), generic download (`cgi-download`), and sysupgrade firmware image upload (`cgi-exec`/`cgi-upload`).
- Removing `cgi-io` without a drop-in replacement breaks core LuCI Web UI administration workflows (backup/restore and Web UI sysupgrade).

## 4. Assessment Conclusion (`HOLD`)

Circumstantial evidence strongly indicates that `openwrt/cgi-io` authors intended open-source distribution under `GPL-2.0-or-later` alongside the preserved ISC and MIT notices (DCO sign-offs on all 43 commits, refactoring lineage from ISC `main.c`, and the same authors maintaining the `PKG_LICENSE:=GPL-2.0-or-later` recipe). However, **because no express file-level or repository-level license text covers the newly authored portions of `util.c`, `util.h`, and `CMakeLists.txt`, and upstream issue `#31846` / PR `#31853` remain unresolved, CeylonWRT cannot declare express third-party license clearance for `cgi-io`**.

Therefore, **`cgi-io` remains on `HOLD`** and blocks CeylonWRT v1.0.0 Stable Release.

## 5. Lawful Remediation Options (For Project Owner Decision)

To clear `cgi-io` lawfully without fabricating permission or treating risk acceptance as a copyright grant:

1. **Option 1 — Upstream Author Confirmation (Lowest Risk, Preferred):**
   Obtain a written license confirmation or merged commit from the upstream authors (`@jow-`, `@hauke`, `@ynezz`, `@blogic`) on `openwrt/cgi-io` or `openwrt/packages#31846` / `#31853` confirming the exact license of `util.c`, `util.h`, and `CMakeLists.txt` (e.g., ISC or `GPL-2.0-or-later`).
2. **Option 2 — Clean-Room SDK Replacement of `util.c` / `util.h` (Engineering Remediation, Independent of Upstream Timeline):**
   Because `main.c` (ISC) and `multipart_parser.c/.h` (MIT) already have explicit permissive headers, and `util.c` / `util.h` is small (~140 lines of standard POSIX file/fd/response helpers originally split out of `main.c`), CeylonWRT can:
   - Either replace `util.c` / `util.h` (and `CMakeLists.txt`) via a clean-room ISC / `GPL-2.0-only` reimplementation built as an SDK package (retaining original ISC `main.c` and MIT `multipart_parser.c/.h` with full notices), **or**
   - Pin an earlier clean commit prior to unheadered `util.c` extraction only if security fixes in `31cb3c89` are re-implemented cleanly under an explicit license (not recommended to drop security fixes — clean-room replacement of `util.c/.h` while keeping all security checks from `main.c` is strictly safer).
   *(Note: Option 2 would require a new SDK package build and subsequent hardware verification in a later phase.)*
3. **Option 3 — Qualified Legal Counsel Determination:**
   Obtain a formal legal opinion from qualified open-source copyright counsel evaluating whether the combination of DCO sign-offs, OpenWrt `PKG_LICENSE:=GPL-2.0-or-later` recipe updates by the exact `util.c`/`util.h` authors (`Stetiar`, `Mehrtens`), and ISC `main.c` refactoring lineage establishes an enforceable implied/express license sufficient for distribution under `GPL-2.0-or-later` with `licenses/cgi-io-notices.txt` and complete corresponding source.
