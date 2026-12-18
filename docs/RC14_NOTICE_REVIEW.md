# RC14 upstream notice review

The [source collection](https://github.com/MadhukaH/CeylonWRT/actions/runs/50254867234) verified 63 pinned upstream archives. The [notice index](RC14_UPSTREAM_NOTICE_INDEX.json) records notice filenames and hashes found inside them. 18 archives had no standalone notice matching the scanner rules.

The following source-header inspection covers those 18 archives. Cues are search results from source files, not a determination of the applicable license. Check complete file headers and upstream terms, including non-code files. An empty cue requires further review.

| Archive | Packages | Declared license | Source header cues | Sample paths |
| --- | --- | --- | --- | --- |
| cgi-io-2026.07.21~31cb3c89.tar.zst | cgi-io | GPL-2.0-or-later | ISC-style permission | main.c |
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

- The cgi-io recipe declares GPL-2.0-or-later while the sampled main.c header contains ISC-style permission. Reconcile the recipe and file-level notices.
- The firewall4 and OpenWrt keyring archives had no matching standalone notice or source-header cue. Review the upstream licensing and key material separately.
- Mixed GPL, LGPL, ISC and BSD-style cues can reflect different files or embedded components. Preserve applicable notices and examine patches and build outputs.
- The MediaTek binary firmware has a separate [redistribution notice](../licenses/MediaTek-Ralink-firmware.txt).

This review does not establish the provenance of the original RC14 binaries or authorize publication.
