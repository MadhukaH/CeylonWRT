# `cgi-io` Clean-Room Independent Replacement Provenance (Phase 74A)

- **Package:** `cgi-io` `2026.07.21~31cb3c89-r2` (SDK-built native APK, `PKG_LICENSE:=ISC MIT`)
- **Status:** Remediated via independent replacement of disputed `util.c`, `util.h`, and `CMakeLists.txt` (pending Phase 74B physical router LuCI upload/backup/sysupgrade confirmation and final maintainer sign-off; public release remains on `HOLD`).
- **Upstream Problem Resolved:** OpenWrt `cgi-io` `2026.07.21~31cb3c89-r1` contained unmarked `util.c`, `util.h`, and `CMakeLists.txt` while upstream `openwrt/packages#31846` and PR `#31853` remained open/unmerged (documented in `docs/STABLE_CGI_IO_REVIEW.md`).

## 1. Clean-Room Separation Methodology & Provenance Record

To establish genuine clean-room separation without copying or translating any disputed source code:

1. **Strict Input Exclusion:** During Phase 71, 72, 73, and 74A engineering work, the source bodies of upstream `util.c`, `util.h`, and `CMakeLists.txt` in `cgi-io-2026.07.21~31cb3c89.tar.zst` were **never opened, read, copied, or translated**.
2. **Legitimate Specification Source:** The required helper interface was derived exclusively from:
   - Explicitly **ISC-licensed** `main.c` (`Copyright (C) 2013 Jo-Philipp Wich`, SHA-256 `71843b08873eb7f8dc05fa76888ea91e8e66e8d160babba57a0b7008e83bc190`), including its call sites and explicit inline security comments;
   - Standard CGI 1.1 (`CONTENT_TYPE`, `CONTENT_LENGTH`, `application/x-www-form-urlencoded`), RFC 3986 percent-encoding, and POSIX path/argument conventions;
   - OpenWrt's GPLv2 `net/cgi-io/Makefile` (`DEPENDS:=+libubox +libubus`, install target `cgi-io`).
3. **Independently Authored Replacement Files (ISC License):**
   - `patches/cgi-io/util.h` (`SPDX-License-Identifier: ISC`, `Copyright (C) 2026 CeylonWRT Contributors`)
   - `patches/cgi-io/util.c` (`SPDX-License-Identifier: ISC`, `Copyright (C) 2026 CeylonWRT Contributors`)
   - `patches/cgi-io/CMakeLists.txt` (`SPDX-License-Identifier: ISC`, `Copyright (C) 2026 CeylonWRT Contributors`)

## 2. Interface Contract Derived from ISC `main.c`

1. `char *datadup(const void *in, size_t len)`: Allocates `len + 1` bytes, copies `len` bytes, appends NUL terminator; fails closed (`NULL`) on `NULL` input or overflow.
2. `char *canonicalize_path(const char *path, size_t len)`: Lexically normalizes `/` separators, `.`, and `..` segments before `rpcd` `fnmatch()` ACL evaluation; rejects empty inputs, embedded NUL bytes, and relative upward traversal (`../...`) by returning `NULL`.
3. `char *postdecode(char **fields, int n_fields)`: Reads `application/x-www-form-urlencoded` POST body from `stdin` (capped at `65,536` bytes, honoring `CONTENT_LENGTH` if set), validates percent-escapes, rejects raw or decoded `%00` NUL bytes, populates `fields[2*i+1]` pointers into the single returned heap buffer freed via `autochar *post`.
4. `char **parse_command(const char *cmdline)`: Two-pass shell-like token splitter returning a single heap allocation freed by `free(args)`, placing tokens contiguously separated by single ASCII spaces (`' '`) so `main.c`'s `args[1] - args[0] - 1` leading-token ACL check and subsequent `args[i][-1] = 0` in-place `execv` splitting work identically; rejects unclosed quotes and trailing lone backslashes.

## 3. Retained Verified Upstream Files & Build Hygiene

| File | Origin & License | SHA-256 Verified by `scripts/stage-cgi-io.py` |
| :--- | :--- | :--- |
| `main.c` | Upstream `31cb3c89`, explicit **ISC** (`Jo-Philipp Wich`) | `71843b08873eb7f8dc05fa76888ea91e8e66e8d160babba57a0b7008e83bc190` |
| `multipart_parser.c` | Upstream `31cb3c89`, explicit **MIT** (`Igor Afonov`) | `9720f77f4ae6655388a9045d2c1b563afcf31c42dfc24310d9ff783d6f3016d61` |
| `multipart_parser.h` | Upstream `31cb3c89`, explicit **MIT** (`Igor Afonov`) | `31a8a7411b69e5147e1c52dc178d5c088a9cbc5a8ea9d9d80520401267fe5d4b` |
| `util.h`, `util.c`, `CMakeLists.txt` | CeylonWRT independent replacement, explicit **ISC** | Verified in `tests/phase74a-remediation.py` |
| Upstream `util.c`, `util.h`, `CMakeLists.txt`, `tests/` | **Removed completely** from SDK build dir and `sdk-source.tar.gz` (`cgi-io-2026.07.21~31cb3c89-clean.tar.gz`) | Confirmed absent |

All notices are preserved in `licenses/cgi-io-notices.txt`.
