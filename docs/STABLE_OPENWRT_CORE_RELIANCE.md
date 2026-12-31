# OpenWrt Core Maintainer Reliance Records (Phase 74A — Pending Explicit Maintainer Sign-Off)

- **Scope:** Evidence-based package-specific determination records for the 4 OpenWrt core packages (`netifd`, `ubox`, `firewall4`, `libnl-tiny1`) flagged during Tier 2 licensing review (`docs/STABLE_TIER2_LICENSING_REVIEW.md`) where some or all source files lack per-file headers and the upstream mirror repository has no root `LICENSE` file.
- **Governance Principle:**
  1. A Developer Certificate of Origin (`Signed-off-by`) alone is **not** treated as blanket permission for imported third-party files; every file's authorship lineage and origin is documented separately below.
  2. **No maintainer signature is fabricated in this document.** Every determination below remains **`PENDING_MAINTAINER_SIGNATURE`** until explicitly reviewed and signed off by the project owner/maintainer prior to final v1.0.0 release clearance.

---

## 1. `netifd` (`2026.02.26~cbb83a18-r2`)

- **OpenWrt Recipe:** `package/network/config/netifd/Makefile` (`PKG_LICENSE:=GPL-2.0`, `PKG_MAINTAINER:=Felix Fietkau <nbd@nbd.name>`).
- **Upstream Source Revision:** `openwrt/netifd` `cbb83a1857407a28a63dc09412a1f209195914ef`.
- **File-Level Audit Summary (`52` files in archive):**
  - `40` C source/header files: Explicit `GPL-2.0-only` headers.
  - `vrf.c`: Lacked header in `cbb83a18`, **expressly resolved upstream** by sole original author `Maxim Anisimov` (with `Felix Fietkau` co-author credit and `Robert Marko` sign-off) adding an explicit `GPL-2.0-only` header in `openwrt/netifd` commit `37c770a6b86d6840b50694f294f9dba9fbd8b58f` (PR `#79`, `2026-05-06`).
  - `examples/*` (`7` files) and `make_ethtool_modes_h.sh` / `scripts/netifd-wireless.sh`: **Not installed** by `Package/netifd/install`.
  - **Only 2 shipped unmarked files:** `scripts/netifd-proto.sh` and `scripts/utils.sh` (installed to `/lib/netifd/`). Git history shows continuous first-party OpenWrt authoring by core maintainers (`Felix Fietkau`, `Hans Dedecker`, `John Crispin`, `Marcin Jurkowski`, `Alexander Meuris`, `Andy Chiang`) with `Signed-off-by` trailers; no imported third-party code identified.
- **Compliance Obligations:** Distribute unmodified OpenWrt `netifd` under `GPL-2.0-only`, preserve GPL-2.0 license text, preserve complete `netifd-2026.02.26~cbb83a18.tar.zst` corresponding source, and retain upstream `37c770a6b86d` author confirmation reference.
- **Maintainer Sign-Off Status:** **`PENDING_MAINTAINER_SIGNATURE`** (Reviewer: `________________`, Date: `__________`).

---

## 2. `ubox` (`2025.10.30~6f78fa49-r1`)

- **OpenWrt Recipe:** `package/system/ubox/Makefile` (`PKG_LICENSE:=GPL-2.0`, `PKG_MAINTAINER:=John Crispin <john@phrozen.org>`).
- **Upstream Source Revision:** `openwrt/ubox` `6f78fa496bf36c55864a41e353df7d13f04b1077`.
- **File-Level Audit Summary (`10` C/header files):**
  - `8/10` files (`kmodloader.c`, `log/logd.c`, `log/logread.c`, `validate/validate.c`, etc.): Explicit `GPL-2.0` / `LGPL-2.1` headers.
  - **2 unmarked files:** `validate/cli.c` (compiled into `/sbin/validate_data`) and `validate/libvalidate.h`.
  - **Authorship Lineage:** Upstream Git commit `0ff5e8917bc3` (`2013-11-14`, `John Crispin <blogic@openwrt.org>`, `Signed-off-by`) created `validate/validate.c` (explicit `GPL-2.0` header), `validate/cli.c`, and `validate/libvalidate.h` in the exact same first-party OpenWrt commit. Subsequent edits were solely by OpenWrt core maintainers (`John Crispin`, `Jo-Philipp Wich`, `Luka Perkov`, `Rosen Penev`); no imported third-party code identified.
- **Compliance Obligations:** Distribute unmodified OpenWrt `ubox` under `GPL-2.0-only`, preserve GPL-2.0 and LGPL-2.1 license texts, and include complete `ubox-2025.10.30~6f78fa49.tar.zst` corresponding source.
- **Maintainer Sign-Off Status:** **`PENDING_MAINTAINER_SIGNATURE`** (Reviewer: `________________`, Date: `__________`).

---

## 3. `firewall4` (`2025.03.17~b6e51575-r2`)

- **OpenWrt Recipe:** `package/network/config/firewall4/Makefile` (`Copyright (C) 2021 Jo-Philipp Wich <jo@mein.io>`, `PKG_MAINTAINER:=Jo-Philipp Wich`, `PKG_LICENSE:=ISC`).
- **Upstream Source Revision:** `openwrt/firewall4` `b6e5157527d361f99ad52eaa6da273cb0f2dfd59`.
- **File-Level Audit Summary (`18` `.uc`/`.sh` files):**
  - All `18` files lack per-file headers and `openwrt/firewall4` has no root `LICENSE` file.
  - **Authorship Lineage:** First-party OpenWrt core project originally authored by `Jo-Philipp Wich` (who also authored `package/network/config/firewall4/Makefile` expressly declaring `PKG_LICENSE:=ISC`), with subsequent maintenance commits by OpenWrt contributors (`Julius Bairaktaris`, `Robert Marko`, etc.) carrying `Signed-off-by` trailers. No imported third-party code identified.
  - **Remaining Residual Risk:** Absence of a root `LICENSE` file in `openwrt/firewall4` means license reliance rests on the author's explicit OpenWrt `Makefile` `PKG_LICENSE:=ISC` declaration plus DCO lineage.
- **Compliance Obligations:** Preserve ISC license text, OpenWrt `Makefile` copyright notice, and complete `firewall4-2025.03.17~b6e51575.tar.zst` corresponding source.
- **Maintainer Sign-Off Status:** **`PENDING_MAINTAINER_SIGNATURE`** (Reviewer: `________________`, Date: `__________`).

---

## 4. `libnl-tiny1` (`2025.12.02~40493a65-r1`)

- **OpenWrt Recipe:** `package/libs/libnl-tiny/Makefile` (`PKG_LICENSE:=LGPL-2.1`, `PKG_MAINTAINER:=Felix Fietkau <nbd@nbd.name>`).
- **Upstream Source Revision:** `openwrt/libnl-tiny` `40493a655d8caa2ccf5206dde1e733abe2920432`.
- **File-Level Audit Summary (`41` files):**
  - All `41` files lack embedded license headers and `openwrt/libnl-tiny` has no root `LICENSE` file.
  - **Authorship Lineage (Distinguishing Imported vs. First-Party Files):**
    - **38 imported/adapted files** (`nl.c`, `msg.c`, `attr.c`, `genl*.c`, `include/netlink/*.h`, etc.): Derived from Thomas Graf's upstream **`libnl`** (licensed under **`LGPL-2.1-only`**), stripped down by `Felix Fietkau` for OpenWrt (headers stripped during early size-reduction fork; LGPL-2.1 provenance preserved in OpenWrt `Makefile` `PKG_LICENSE:=LGPL-2.1`). Because these files are **imported from upstream `libnl`**, DCO trailers in `openwrt/libnl-tiny` do NOT replace upstream `libnl`'s `LGPL-2.1` terms — compliance MUST satisfy `LGPL-2.1` (complete corresponding source + LGPL-2.1 license text + dynamic linking via `/usr/lib/libnl-tiny.so.1`).
    - **2 first-party OpenWrt helper files** (`unl.c`, `include/unl.h`): Authored by `Felix Fietkau` (`PKG_MAINTAINER`, `c291088f631d`) and split into the standalone Git repository by `Petr Stetiar` (`5b350e42d1fd`) under `PKG_LICENSE:=LGPL-2.1` with DCO trailers.
    - **1 CI helper** (`.github/workflows/scripts/ci_helpers.sh`): Not compiled or shipped in ROM.
- **Compliance Obligations:** Preserve `LGPL-2.1` license text, dynamic linking of `/usr/lib/libnl-tiny.so.1`, upstream `libnl` attribution, and complete `libnl-tiny-2025.12.02~40493a65.tar.zst` corresponding source.
- **Maintainer Sign-Off Status:** **`PENDING_MAINTAINER_SIGNATURE`** (Reviewer: `________________`, Date: `__________`).
