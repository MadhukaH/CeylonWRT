# `mtd` Legacy RSA MD5 Remediation Record (Phase 74A)

- **Package:** `mtd` `28` (SDK-built native APK from pinned OpenWrt `446ac3d79a80a3c0097c1e357f45537c3b095c2d`, `PKG_LICENSE:=GPL-2.0+`)
- **Staging Script:** `scripts/stage-mtd-libubox-md5.py`
- **Preserved Notice File:** `licenses/libubox-md5-notices.txt`

## 1. Independent Verification of `libubox` MD5 Licensing & Compatibility

Before modifying `mtd`, `libubox-2026.11.02~ff13b89e` (`md5.c` and `md5.h`) was inspected directly:

1. **Wrapper License:** Explicit **ISC** (`Copyright (C) 2014 Felix Fietkau <nbd@openwrt.org>`).
2. **Core Implementation License:** Explicit **Public Domain** with permissive zero-clause fallback (`Alexander Peslyak / Solar Designer, 2001`, *"No copyright is claimed, and the software is hereby placed in the public domain... Redistribution and use in source and binary forms, with or without modification, are permitted"*).
3. **GPL-2.0+ Compatibility:** Both ISC and Public Domain / zero-clause BSD are 100% compatible with `GPL-2.0+` (`package/system/mtd`), eliminating the 1990 RSA Data Security, Inc. MD5 identification/advertising clause completely.
4. **Zero New Dependencies:** Upstream `mtd.c` ALREADY includes `<libubox/md5.h>` for `mtd_verify()` and `mtd/src/Makefile` ALREADY links `LDFLAGS += -lubox`.

## 2. Exact Minimal SDK Changes

1. Deleted `package/system/mtd/src/md5.c` and `package/system/mtd/src/md5.h` (legacy 1990 RSA MD5) from both the SDK build directory and archived `sdk-source.tar.gz`.
2. Removed `md5.o` from `obj`, `obj.seama`, `obj.wrg`, and `obj.wrgg` in `src/Makefile`.
3. Updated `src/seama.c`, `src/wrg.c`, and `src/wrgg.c` to include `<libubox/md5.h>` and call `md5_ctx_t` / `md5_begin()` / `md5_hash()` / `md5_end()` with the exact same byte buffers, field order, and 16-byte output digest semantics as before.
4. Confirmed `CONFIG_MTD_REDBOOT_PARTS` is unset in upstream OpenWrt `25.12.7` kernel `6.12.122` (`ramips/mt7621`), so `FIS_SUPPORT` remains identical to upstream `mtd-27`.
5. Bumped `PKG_RELEASE:=27` -> `PKG_RELEASE:=28` (`mtd-28.apk`) and strictly bound `mtd=28` in `scripts/bind-sdk-versions.py` so upstream `mtd-27` can never be silently substituted.

## 3. Unchanged Safety Guarantees

- **Zero changes** to partition layouts, erase block alignment, flash addresses, `mtd_write()`, `mtd_erase()`, `mtd_unlock()`, `trx.c`, `tpl_ramips_recoveryflag.c`, `linksys_bootcount.c`, or `fwtool` hardware compatibility checks.
- **Equivalence Verification:** Offline RFC 1321 + SEAMA + WRG + WRGG03 MD5 digest equivalence tests and isolated `qemu-mipsel` binary verification are executed automatically in `tests/phase74a-mips-equivalence.py`. No destructive flash operation is ever performed during Phase 74A.
