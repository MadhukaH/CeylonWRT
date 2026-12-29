# Phase 62 | Local engineering decisions

Build 52360782599 only. [Branding](STABLE_BRANDING.json) records the maintainer's
permission to redistribute the logo and three backgrounds with the firmware.
The hashes cover their shipped representations. No rights for unrelated
theme assets are inferred. [Outstanding checks](STABLE_OPEN_ITEMS.csv) and
[notice extracts](STABLE_PARTIAL_NOTICES.txt) accompany this review.

The 23 positive decisions below concern the installed payload only, conditional
on preserving all listed notices, matching source and modifications. These
are engineering assessments, not a maintainer signature, standalone APK
clearance or a decision about the combined distribution. The current source
review JSON supersedes earlier triage counts and scope notes. Previous
archives remain historical. The stable assembly and release gates remain
closed. The review requires independent assessment before distribution.

## Recorded package decisions

- **coreutils** — Installed ROM only: sole owned file is empty coreutils.list. No standalone code or library in this record. Dependencies, actual providers, standalone APKs and project overlays excluded.
- **curl** — Carry curl COPYING including advertising restriction. The MIT package field is shorthand. No-docs build patch retained.
- **jansson4** — Keep the complete project LICENSE including Lucent terms with copies and supporting documentation. CMake patch in recipe tree.
- **kmod-nf-conntrack6** — Installed ROM only: sole owned file is empty kmod-nf-conntrack6.list. No standalone code or library in this record. Dependencies, actual providers, standalone APKs and project overlays excluded.
- **kmod-nf-log6** — Installed ROM only: sole owned file is empty kmod-nf-log6.list. No standalone code or library in this record. Dependencies, actual providers, standalone APKs and project overlays excluded.
- **libcurl4** — Carry curl COPYING with its own permission and advertising restriction for the shared library. Linked libraries separate.
- **libjson-c5** — Retain both MIT blocks in COPYING including Haszlakiewicz and Metaparadigm notices. Build patches in recipe tree.
- **libnghttp2-14** — Keep nghttp2 library COPYING including both attributions. Test suite and CLI outside this scope.
- **libpthread** — Installed ROM only: sole owned file is empty libpthread.list. No standalone code or library in this record. Dependencies, actual providers, standalone APKs and project overlays excluded.
- **librt** — Installed ROM only: sole owned file is empty librt.list. No standalone code or library in this record. Dependencies, actual providers, standalone APKs and project overlays excluded.
- **luci** — Installed ROM only: sole owned file is empty luci.list. No standalone code or library in this record. Dependencies, actual providers, standalone APKs and project overlays excluded.
- **luci-app-argon-config** — Installed ROM only: sole owned file is empty luci-app-argon-config.list. No standalone code or library in this record. Dependencies, actual providers, standalone APKs and project overlays excluded.
- **luci-light** — Installed ROM only: sole owned file is empty luci-light.list. No standalone code or library in this record. Dependencies, actual providers, standalone APKs and project overlays excluded.
- **luci-mod-admin-full** — Installed ROM only: sole owned file is empty luci-mod-admin-full.list. No standalone code or library in this record. Dependencies, actual providers, standalone APKs and project overlays excluded.
- **techdisk-lte-band-manager** — Verbatim shell source in ROM. Retain GPL-2.0-only headers and LICENSE, Makefile and source in corresponding-source.tar.gz. Dependencies separate.
- **ucode-mod-digest** — Keep ISC notice from lib/digest.c alongside upstream LICENSE. Include pinned recipe patches. Shared libraries and other modules excluded.
- **ucode-mod-fs** — Keep ISC notice from lib/fs.c alongside upstream LICENSE. Include pinned recipe patches. Shared libraries and other modules excluded.
- **ucode-mod-log** — Keep ISC notice from lib/log.c alongside upstream LICENSE. Include pinned recipe patches. Shared libraries and other modules excluded.
- **ucode-mod-math** — Keep ISC notice from lib/math.c alongside upstream LICENSE. Include pinned recipe patches. Shared libraries and other modules excluded.
- **ucode-mod-ubus** — Keep ISC notice from lib/ubus.c alongside upstream LICENSE. Include pinned recipe patches. Shared libraries and other modules excluded.
- **ucode-mod-uci** — Keep ISC notice from lib/uci.c alongside upstream LICENSE. Include pinned recipe patches. Shared libraries and other modules excluded.
- **ucode-mod-uloop** — Keep ISC notice from lib/uloop.c alongside upstream LICENSE. Include pinned recipe patches. Shared libraries and other modules excluded.
- **zlib** — Keep LICENSE. Preserve attribution, do not misrepresent origin and mark altered sources. No recipe patch identified.

## Remaining decisions

- 143 general cases need compiled-object, source, notice and dependency checks.
- 23 special cases include chat, GCC runtime components, musl libc, collectd,
  bundled themes, third-party scripts and web assets.
- Five mt76 records need a driver determination separate from the radio grant.
- Four records need conflicting license declarations resolved. Inspect
  lib/nl80211.c and lib/rtnl.c under ucode and the two lucihttp packages.
- cgi-io still needs a determination about the unmarked utility contributions.

Separately retain the first-login hardware hold, manifest review, package
source completeness check and exact-build maintainer approval. Do not reuse
the RC21 signature.
