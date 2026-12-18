# RC14 upstream notice review

The [source collection](https://github.com/MadhukaH/CeylonWRT/actions/runs/50254867234) verified 63 pinned upstream archives. The [notice index](RC14_UPSTREAM_NOTICE_INDEX.json) records notice filenames and hashes found inside them. 18 archives had no standalone notice matching the scanner rules.

The following source-header inspection covers those 18 archives. Cues are search results from source files, not a determination of the applicable license. Check complete file headers and upstream terms, including non-code files. An empty cue requires further review.

| Archive | Packages | Declared license | Source header cues | Sample paths |
| --- | --- | --- | --- | --- |
| cgi-io-2026.07.21~31cb3c89.tar.zst | cgi-io | GPL-2.0-or-later (recipe) | ISC and MIT file notices | main.c, multipart_parser.c, multipart_parser.h |
| comgt.0.32.tgz | comgt, comgt-ncm | GPL-2.0-or-later (recipe declaration) | GPL text | comgt.0.32/comgt.c, comgt.0.32/comgt.h, comgt.0.32/gpl.txt |
| firewall4-2025.03.17~b6e51575.tar.zst | firewall4 | ISC | No matching source-header cue | — |
| fstools-2026.05.23~16718b6e.tar.zst | fstools | GPL-2.0 (target BOM reference) | GPL text, LGPL text, SPDX GPL-2.0-or-later | block.c, factoryreset.c, libblkid-tiny/blkidP.h |
| fwtool-2025.10.03~04cd252e.tar.zst | fwtool | GPL-2.0 (target BOM reference) | GPL text, ISC-style permission | crc32.h, fwimage.h, fwtool.c |
| jsonfilter-2026.03.16~b9034210.tar.zst | jsonfilter | ISC | ISC-style permission | ast.c, ast.h, lexer.c |
| libnl-tiny-2025.12.02~40493a65.tar.zst | libnl-tiny1 | LGPL-2.1 | No matching source-header cue | — |
| netifd-2026.02.26~cbb83a18.tar.zst | netifd | GPL-2.0 | GPL text | alias.c, bonding.c, bridge.c |
| openwrt-keyring-2025.12.10~f0670054.tar.zst | openwrt-keyring | GPL-2.0 | No matching source-header cue | — |
| procd-2026.03.13~58eb263d.tar.zst | procd, procd-seccomp, procd-ujail | GPL-2.0 | GPL text, ISC-style permission, LGPL text | container.h, hotplug-dispatch.c, initd/early.c |
| rpcd-2026.10.04~d99f703e.tar.zst | rpcd, rpcd-mod-file, rpcd-mod-iwinfo, rpcd-mod-ucode | ISC | ISC-style permission, SPDX ISC OR MIT | exec.c, file.c, include/rpcd/exec.h |
| ubox-2025.10.30~6f78fa49.tar.zst | getrandom, logd, ubox | GPL-2.0 | GPL text, LGPL text | getrandom.c, kmodloader.c, log/logd.c |
| uci-2025.12.02~66127cd7.tar.zst | libuci20250120, uci | LGPL-2.1 | GPL text, LGPL text | blob.c, cli.c, delta.c |
| uclient-2026.06.07~daad21fa.tar.zst | libuclient20201210, uclient-fetch | ISC | BSD-style permission, ISC-style permission | progress.c, uclient-backend.h, uclient-fetch.c |
| uhttpd-2026.11.05~93b05e0b.tar.zst | uhttpd, uhttpd-mod-ubus | ISC | ISC-style permission | auth.c, cgi.c, client.c |
| uqmi-2025.07.30~7914da43.tar.zst | uqmi | GPL-2.0 (recipe declaration) | GPL text, SPDX GPL-2.0+ | uqmid/osmocom/fsm.c, uqmid/osmocom/utils.c, uqmid/ubus.c |
| usign-2025.10.03~c4c72b1b.tar.zst | usign | ISC | ISC-style permission | base64.c, main.c, sha512.c |
| ustream-ssl-2026.03.01~99f1c0db.tar.zst | libustream-mbedtls20201210 | ISC | ISC-style permission | ustream-example-server.c, ustream-internal.h, ustream-io-openssl.c |

## Items requiring review

- The cgi-io recipe and file notices differ. See the detailed review below.
- The firewall4 and OpenWrt keyring archives had no matching standalone notice or source-header cue. Review the upstream licensing and key material separately.
- Mixed GPL, LGPL, ISC and BSD-style cues can reflect different files or embedded components. Preserve applicable notices and examine patches and build outputs.
- The MediaTek binary firmware has a separate [redistribution notice](../licenses/MediaTek-Ralink-firmware.txt).

The [binary provenance review](RC14_BINARY_PROVENANCE.md) covers installed package identities and file contents. This notice review does not authorize publication.

## cgi-io license discrepancy

The [OpenWrt recipe](https://github.com/openwrt/packages/blob/f36e3e98df4472c65e1e53c87a92894af0ac58ce/net/cgi-io/Makefile) declares `GPL-2.0-or-later`. The pinned [main.c](https://github.com/openwrt/cgi-io/blob/31cb3c89f02d918d7f17bf62a80c852fc38a1ca1/main.c) contains an ISC notice. The multipart parser source and header identify MIT. The upstream tree has no standalone license file. `util.c` and `util.h` lack explicit license headers. The [refactoring commit](https://github.com/openwrt/cgi-io/commit/6b0615b728ede4290c15526b3ed0151d9d78da91) moved utility functions out of `main.c`, but does not add a license notice.

The recipe declaration and file notices are recorded separately. The [preserved notices](../licenses/cgi-io-notices.txt) retain the upstream attribution and include the standard MIT text. The archive SHA-256 matches the recipe and all 28 archive files match the pinned Git tree. The [binary review](RC14_BINARY_PROVENANCE.md) also matches the installed executable to the signed OpenWrt package metadata. The source-level discrepancy remains open for upstream clarification, especially for files without explicit notices.

The refactor removed `parse_command`, `postdecode` and `canonicalize_path`
from the earlier ISC-noticed main.c and introduced them in util.c. Later
commits changed util.c without adding a separate license header. This history
supports retaining the ISC notice for the moved code. It does not establish
the licensing terms for every subsequent contribution.

The pinned source performs path normalization before the download ACL check.
The [upstream advisory](https://github.com/openwrt/openwrt/security/advisories/GHSA-jw5r-xhf5-2xcq)
describes the earlier issue. The signed binary matches the installed file.
Its exact source build and runtime behavior remain unverified.

The [upstream clarification request](https://github.com/openwrt/packages/issues/31846)
asks for the terms of unmarked files and the package build's source reference.
The issue is open. Its response has not yet been incorporated into this review.
