# Stable candidate package review

Build 52360782599, commit c70b8fe. Private distribution review only. No package approval is recorded here.
Join each row by name and version to STABLE_SOURCE_REVIEW.json for the source and notice hashes,
STABLE_BINARY_PROVENANCE.json for APK and recipe details and STABLE_FILE_COMPARISON.json for changes.
All referenced digests were checked against the private baseline and two build archives.

Scope identifies a specific question. Index means that the record depends on a header index or recipe tree.
Text indicates a mapped notice file. Archive indicates a project archive reference.
Counts show mapped notice files / header candidates in the upstream source index and recipe directory.
Markers are keyword matches in selected notice and recipe excerpts, not license findings.
Shared archives can contain unrelated code. A dash does not establish absence of a grant.
The next checks require review of included files and linked components before distribution.

| Package | Version | Declared | Review | Counts | Markers | Remaining check |
|---|---|---|---|---|---|---|
| apk-mbedtls | 3.0.5-r3 | GPL-2.0-only | Text | 1/0 | GPL | Map installed objects to build scripts, patches and corresponding source. |
| base-files | 1722~be3d18fc70 | GPL-2.0 | Index | 0/4 | GPL | Map installed objects to build scripts, patches and corresponding source. Review 6 payload differences. Inspect individual grants, including unmarked files. |
| busybox | 1.37.0-r8 | GPL-2.0 | Text | 2/0 | GPL, BSD | Map installed objects to build scripts, patches and corresponding source. Review 1 payload differences. |
| ca-bundle | 20261130-r1 | GPL-2.0-or-later MPL-2.0 | Scope | 1/0 | GPL | Keep generated certificate data and MPL source provenance separate from the GPL recipe. |
| cgi-io | 2026.07.21~31cb3c89-r1 | GPL-2.0-or-later | Scope | 0/9 | GPL | ISC main.c and MIT parser. No explicit util.c or util.h grant. Obtain scope confirmation or a documented legal determination for this revision. |
| chat | 2.5.2-r5 | BSD-4-Clause | Scope | 6/0 | GPL, MIT, BSD, ISC | chat.c carries MIT SPDX. Reconcile BSD-4-Clause package metadata with all linked objects and advertising obligations. |
| collectd | 5.12.3-r1 | MIT GPL-2.0-or-later | Scope | 1/0 | GPL, MIT | Separate plugin and daemon terms. Verify linked GPL and MIT components and corresponding build sources. |
| collectd-mod-cpu | 5.12.3-r1 | MIT GPL-2.0-or-later | Scope | 1/0 | GPL, MIT | Separate plugin and daemon terms. Verify linked GPL and MIT components and corresponding build sources. |
| collectd-mod-interface | 5.12.3-r1 | MIT GPL-2.0-or-later | Scope | 1/0 | GPL, MIT | Separate plugin and daemon terms. Verify linked GPL and MIT components and corresponding build sources. |
| collectd-mod-iwinfo | 5.12.3-r1 | MIT GPL-2.0-or-later | Scope | 1/0 | GPL, MIT | Separate plugin and daemon terms. Verify linked GPL and MIT components and corresponding build sources. |
| collectd-mod-load | 5.12.3-r1 | MIT GPL-2.0-or-later | Scope | 1/0 | GPL, MIT | Separate plugin and daemon terms. Verify linked GPL and MIT components and corresponding build sources. |
| collectd-mod-memory | 5.12.3-r1 | MIT GPL-2.0-or-later | Scope | 1/0 | GPL, MIT | Separate plugin and daemon terms. Verify linked GPL and MIT components and corresponding build sources. |
| collectd-mod-network | 5.12.3-r1 | MIT GPL-2.0-or-later | Scope | 1/0 | GPL, MIT | Separate plugin and daemon terms. Verify linked GPL and MIT components and corresponding build sources. |
| collectd-mod-rrdtool | 5.12.3-r1 | MIT GPL-2.0-or-later | Scope | 1/0 | GPL, MIT | Separate plugin and daemon terms. Verify linked GPL and MIT components and corresponding build sources. |
| collectd-mod-uptime | 5.12.3-r1 | MIT GPL-2.0-or-later | Scope | 1/0 | GPL, MIT | Separate plugin and daemon terms. Verify linked GPL and MIT components and corresponding build sources. |
| comgt | 0.32-r37 | GPL-2.0+ | Index | 0/11 | GPL | Map installed objects to build scripts, patches and corresponding source. Inspect individual grants, including unmarked files. |
| comgt-ncm | 0.32-r37 | GPL-2.0+ | Index | 0/11 | GPL | Map installed objects to build scripts, patches and corresponding source. Review 1 payload differences. Inspect individual grants, including unmarked files. |
| coreutils | 9.9-r2 | GPL-3.0-or-later | Text | 1/0 | GPL | Map installed objects to build scripts, patches and corresponding source. |
| coreutils-timeout | 9.9-r2 | GPL-3.0-or-later | Text | 1/0 | GPL | Map installed objects to build scripts, patches and corresponding source. |
| curl | 8.23.0-r1 | MIT | Text | 1/0 | ISC | Retain applicable authorship, permission and disclaimer text. |
| dnsmasq | 2.93-r6 | GPL-2.0 | Text | 2/0 | GPL | Map installed objects to build scripts, patches and corresponding source. |
| dropbear | 2026.95-r2 | MIT | Text | 4/0 | MIT | Retain applicable authorship, permission and disclaimer text. Review 1 payload differences. |
| firewall4 | 2025.03.17~b6e51575-r2 | ISC | Scope | 0/0 | — | Header index has no hits. Inspect source and templates manually. |
| flock | 2.41.5-r1 | MIT | Scope | 6/0 | GPL, BSD | Top-level util-linux COPYING covers multiple tools. Verify sys-utils/flock.c and linked libraries. |
| fstools | 2026.05.23~16718b6e-r1 | GPL-2.0 | Index | 0/60 | GPL | Map installed objects to build scripts, patches and corresponding source. Inspect individual grants, including unmarked files. |
| fwtool | 2025.10.03~04cd252e-r1 | GPL-2.0 | Index | 0/6 | GPL | Map installed objects to build scripts, patches and corresponding source. Inspect individual grants, including unmarked files. |
| getrandom | 2025.10.30~6f78fa49-r1 | GPL-2.0 | Index | 0/10 | — | Map installed objects to build scripts, patches and corresponding source. Inspect individual grants, including unmarked files. |
| hostapd-common | 2025.08.26~ca266cc2-r11 | BSD-3-Clause | Text | 1/0 | — | Retain applicable authorship, permission and disclaimer text. |
| iw | 6.17-r1 | GPL-2.0 | Text | 1/0 | ISC | Map installed objects to build scripts, patches and corresponding source. |
| jansson4 | 2.14.1-r1 | MIT | Text | 1/0 | MIT, ISC | Retain applicable authorship, permission and disclaimer text. |
| jshn | 2026.11.02~ff13b89e-r1 | ISC | Text | 1/0 | ISC | Retain applicable authorship, permission and disclaimer text. |
| jsonfilter | 2026.03.16~b9034210-r1 | ISC | Index | 0/10 | — | Retain applicable authorship, permission and disclaimer text. Inspect individual grants, including unmarked files. |
| kernel | 6.12.122~056a353a2942e6b1168b526f60e3c1e1-r1 | GPL-2.0-only | Text | 2/0 | GPL | Map installed objects to build scripts, patches and corresponding source. |
| kmod-cfg80211 | 6.12.122.6.18.67-r1 | GPL-2.0-only | Text | 3/0 | GPL, MIT, Apache | Map installed objects to build scripts, patches and corresponding source. |
| kmod-crypto-aead | 6.12.122-r1 | GPL-2.0-only | Text | 2/0 | GPL | Map installed objects to build scripts, patches and corresponding source. |
| kmod-crypto-authenc | 6.12.122-r1 | GPL-2.0-only | Text | 2/0 | GPL | Map installed objects to build scripts, patches and corresponding source. |
| kmod-crypto-ccm | 6.12.122-r1 | GPL-2.0-only | Text | 2/0 | GPL | Map installed objects to build scripts, patches and corresponding source. |
| kmod-crypto-cmac | 6.12.122-r1 | GPL-2.0-only | Text | 2/0 | GPL | Map installed objects to build scripts, patches and corresponding source. |
| kmod-crypto-crc32c | 6.12.122-r1 | GPL-2.0-only | Text | 2/0 | GPL | Map installed objects to build scripts, patches and corresponding source. |
| kmod-crypto-ctr | 6.12.122-r1 | GPL-2.0-only | Text | 2/0 | GPL | Map installed objects to build scripts, patches and corresponding source. |
| kmod-crypto-des | 6.12.122-r1 | GPL-2.0-only | Text | 2/0 | GPL | Map installed objects to build scripts, patches and corresponding source. |
| kmod-crypto-gcm | 6.12.122-r1 | GPL-2.0-only | Text | 2/0 | GPL | Map installed objects to build scripts, patches and corresponding source. |
| kmod-crypto-geniv | 6.12.122-r1 | GPL-2.0-only | Text | 2/0 | GPL | Map installed objects to build scripts, patches and corresponding source. |
| kmod-crypto-gf128 | 6.12.122-r1 | GPL-2.0-only | Text | 2/0 | GPL | Map installed objects to build scripts, patches and corresponding source. |
| kmod-crypto-ghash | 6.12.122-r1 | GPL-2.0-only | Text | 2/0 | GPL | Map installed objects to build scripts, patches and corresponding source. |
| kmod-crypto-hash | 6.12.122-r1 | GPL-2.0-only | Text | 2/0 | GPL | Map installed objects to build scripts, patches and corresponding source. |
| kmod-crypto-hmac | 6.12.122-r1 | GPL-2.0-only | Text | 2/0 | GPL | Map installed objects to build scripts, patches and corresponding source. |
| kmod-crypto-hw-eip93 | 6.12.122-r1 | GPL-2.0-only | Text | 2/0 | GPL | Map installed objects to build scripts, patches and corresponding source. |
| kmod-crypto-manager | 6.12.122-r1 | GPL-2.0-only | Text | 2/0 | GPL | Map installed objects to build scripts, patches and corresponding source. |
| kmod-crypto-md5 | 6.12.122-r1 | GPL-2.0-only | Text | 2/0 | GPL | Map installed objects to build scripts, patches and corresponding source. |
| kmod-crypto-null | 6.12.122-r1 | GPL-2.0-only | Text | 2/0 | GPL | Map installed objects to build scripts, patches and corresponding source. |
| kmod-crypto-rng | 6.12.122-r1 | GPL-2.0-only | Text | 2/0 | GPL | Map installed objects to build scripts, patches and corresponding source. |
| kmod-crypto-seqiv | 6.12.122-r1 | GPL-2.0-only | Text | 2/0 | GPL | Map installed objects to build scripts, patches and corresponding source. |
| kmod-crypto-sha1 | 6.12.122-r1 | GPL-2.0-only | Text | 2/0 | GPL | Map installed objects to build scripts, patches and corresponding source. |
| kmod-crypto-sha256 | 6.12.122-r1 | GPL-2.0-only | Text | 2/0 | GPL | Map installed objects to build scripts, patches and corresponding source. |
| kmod-crypto-sha3 | 6.12.122-r1 | GPL-2.0-only | Text | 2/0 | GPL | Map installed objects to build scripts, patches and corresponding source. |
| kmod-crypto-sha512 | 6.12.122-r1 | GPL-2.0-only | Text | 2/0 | GPL | Map installed objects to build scripts, patches and corresponding source. |
| kmod-gpio-button-hotplug | 6.12.122-r5 | GPL-2.0 | Index | 0/2 | GPL | Map installed objects to build scripts, patches and corresponding source. Inspect individual grants, including unmarked files. |
| kmod-leds-gpio | 6.12.122-r1 | GPL-2.0-only | Text | 2/0 | GPL | Map installed objects to build scripts, patches and corresponding source. |
| kmod-lib-crc32c | 6.12.122-r1 | GPL-2.0-only | Text | 2/0 | GPL | Map installed objects to build scripts, patches and corresponding source. |
| kmod-mac80211 | 6.12.122.6.18.67-r1 | GPL-2.0-only | Text | 3/0 | GPL, MIT, Apache | Map installed objects to build scripts, patches and corresponding source. |
| kmod-mii | 6.12.122-r1 | GPL-2.0-only | Text | 2/0 | GPL | Map installed objects to build scripts, patches and corresponding source. |
| kmod-mt76-core | 6.12.122.2026.03.19~39c960c3-r4 | BSD-3-Clause-Clear | Scope | 2/0 | BSD | mt76 LICENSE says BSD-3-Clause. Reconcile Clear declaration. Map each included radio blob to its grant and preserve Ralink terms. |
| kmod-mt7603 | 6.12.122.2026.03.19~39c960c3-r4 | BSD-3-Clause-Clear | Scope | 2/0 | BSD | mt76 LICENSE says BSD-3-Clause. Reconcile Clear declaration. Map each included radio blob to its grant and preserve Ralink terms. |
| kmod-mt76x02-common | 6.12.122.2026.03.19~39c960c3-r4 | BSD-3-Clause-Clear | Scope | 2/0 | BSD | mt76 LICENSE says BSD-3-Clause. Reconcile Clear declaration. Map each included radio blob to its grant and preserve Ralink terms. |
| kmod-mt76x2 | 6.12.122.2026.03.19~39c960c3-r4 | BSD-3-Clause-Clear | Scope | 2/0 | BSD | mt76 LICENSE says BSD-3-Clause. Reconcile Clear declaration. Map each included radio blob to its grant and preserve Ralink terms. |
| kmod-mt76x2-common | 6.12.122.2026.03.19~39c960c3-r4 | BSD-3-Clause-Clear | Scope | 2/0 | BSD | mt76 LICENSE says BSD-3-Clause. Reconcile Clear declaration. Map each included radio blob to its grant and preserve Ralink terms. |
| kmod-nf-conntrack | 6.12.122-r1 | GPL-2.0-only | Text | 2/0 | GPL | Map installed objects to build scripts, patches and corresponding source. |
| kmod-nf-conntrack6 | 6.12.122-r1 | GPL-2.0-only | Text | 2/0 | GPL | Map installed objects to build scripts, patches and corresponding source. |
| kmod-nf-flow | 6.12.122-r1 | GPL-2.0-only | Text | 2/0 | GPL | Map installed objects to build scripts, patches and corresponding source. |
| kmod-nf-log | 6.12.122-r1 | GPL-2.0-only | Text | 2/0 | GPL | Map installed objects to build scripts, patches and corresponding source. |
| kmod-nf-log6 | 6.12.122-r1 | GPL-2.0-only | Text | 2/0 | GPL | Map installed objects to build scripts, patches and corresponding source. |
| kmod-nf-nat | 6.12.122-r1 | GPL-2.0-only | Text | 2/0 | GPL | Map installed objects to build scripts, patches and corresponding source. |
| kmod-nf-reject | 6.12.122-r1 | GPL-2.0-only | Text | 2/0 | GPL | Map installed objects to build scripts, patches and corresponding source. |
| kmod-nf-reject6 | 6.12.122-r1 | GPL-2.0-only | Text | 2/0 | GPL | Map installed objects to build scripts, patches and corresponding source. |
| kmod-nfnetlink | 6.12.122-r1 | GPL-2.0-only | Text | 2/0 | GPL | Map installed objects to build scripts, patches and corresponding source. |
| kmod-nft-core | 6.12.122-r1 | GPL-2.0-only | Text | 2/0 | GPL | Map installed objects to build scripts, patches and corresponding source. |
| kmod-nft-fib | 6.12.122-r1 | GPL-2.0-only | Text | 2/0 | GPL | Map installed objects to build scripts, patches and corresponding source. |
| kmod-nft-nat | 6.12.122-r1 | GPL-2.0-only | Text | 2/0 | GPL | Map installed objects to build scripts, patches and corresponding source. |
| kmod-nft-offload | 6.12.122-r1 | GPL-2.0-only | Text | 2/0 | GPL | Map installed objects to build scripts, patches and corresponding source. |
| kmod-nls-base | 6.12.122-r1 | GPL-2.0-only | Text | 2/0 | GPL | Map installed objects to build scripts, patches and corresponding source. |
| kmod-usb-common | 6.12.122-r1 | GPL-2.0-only | Text | 2/0 | GPL | Map installed objects to build scripts, patches and corresponding source. |
| kmod-usb-core | 6.12.122-r1 | GPL-2.0-only | Text | 2/0 | GPL | Map installed objects to build scripts, patches and corresponding source. |
| kmod-usb-net | 6.12.122-r1 | GPL-2.0-only | Text | 2/0 | GPL | Map installed objects to build scripts, patches and corresponding source. |
| kmod-usb-net-cdc-ether | 6.12.122-r1 | GPL-2.0-only | Text | 2/0 | GPL | Map installed objects to build scripts, patches and corresponding source. |
| kmod-usb-net-cdc-ncm | 6.12.122-r1 | GPL-2.0-only | Text | 2/0 | GPL | Map installed objects to build scripts, patches and corresponding source. |
| kmod-usb-net-huawei-cdc-ncm | 6.12.122-r1 | GPL-2.0-only | Text | 2/0 | GPL | Map installed objects to build scripts, patches and corresponding source. |
| kmod-usb-net-qmi-wwan | 6.12.122-r1 | GPL-2.0-only | Text | 2/0 | GPL | Map installed objects to build scripts, patches and corresponding source. |
| kmod-usb-serial | 6.12.122-r1 | GPL-2.0-only | Text | 2/0 | GPL | Map installed objects to build scripts, patches and corresponding source. |
| kmod-usb-serial-option | 6.12.122-r1 | GPL-2.0-only | Text | 2/0 | GPL | Map installed objects to build scripts, patches and corresponding source. |
| kmod-usb-serial-wwan | 6.12.122-r1 | GPL-2.0-only | Text | 2/0 | GPL | Map installed objects to build scripts, patches and corresponding source. |
| kmod-usb-wdm | 6.12.122-r1 | GPL-2.0-only | Text | 2/0 | GPL | Map installed objects to build scripts, patches and corresponding source. |
| kmod-usb-xhci-hcd | 6.12.122-r1 | GPL-2.0-only | Text | 2/0 | GPL | Map installed objects to build scripts, patches and corresponding source. |
| kmod-usb-xhci-mtk | 6.12.122-r1 | GPL-2.0-only | Text | 2/0 | GPL | Map installed objects to build scripts, patches and corresponding source. |
| kmod-usb3 | 6.12.122-r1 | GPL-2.0-only | Text | 2/0 | GPL | Map installed objects to build scripts, patches and corresponding source. |
| libatomic1 | 14.3.0-r5 | GPL-3.0-with-GCC-exception | Scope | 6/0 | GPL | Check GCC Runtime Library Exception eligibility and compilation evidence. Preserve COPYING3 and COPYING.RUNTIME. |
| libblobmsg-json20260213 | 2026.11.02~ff13b89e-r1 | ISC | Text | 1/0 | ISC | Retain applicable authorship, permission and disclaimer text. |
| libc | 1.2.5-r5 | GPL-3.0-with-GCC-exception | Scope | 1/0 | MIT | musl COPYRIGHT specifies MIT with component exceptions. Do not rely on inherited GCC metadata. |
| libcap | 2.69-r1 | GPL-2.0-only | Scope | 4/0 | GPL, BSD | Check selected GPL route against the upstream dual license and embedded notices. |
| libcurl4 | 8.23.0-r1 | MIT | Text | 1/0 | ISC | Retain applicable authorship, permission and disclaimer text. |
| libgcc1 | 14.3.0-r5 | GPL-3.0-with-GCC-exception | Scope | 6/0 | GPL | Check GCC Runtime Library Exception eligibility and compilation evidence. Preserve COPYING3 and COPYING.RUNTIME. |
| libiwinfo-data | 2026.12.16~fddb8642-r1 | GPL-2.0 | Text | 1/0 | GPL | Map installed objects to build scripts, patches and corresponding source. |
| libiwinfo20230701 | 2026.12.16~fddb8642-r1 | GPL-2.0 | Text | 1/0 | GPL | Map installed objects to build scripts, patches and corresponding source. |
| libjson-c5 | 0.18-r1 | MIT | Text | 1/0 | MIT | Retain applicable authorship, permission and disclaimer text. |
| libjson-script20260213 | 2026.11.02~ff13b89e-r1 | ISC | Text | 1/0 | ISC | Retain applicable authorship, permission and disclaimer text. |
| libltdl7 | 2.5.4-r1 | GPL-2.0+ | Scope | 2/0 | GPL | Check library exception and linked components separately from libtool. |
| liblucihttp-ucode | 2023.03.15~9b5b683f-r1 | ISC | Text | 1/0 | MIT | Retain applicable authorship, permission and disclaimer text. |
| liblucihttp0 | 2023.03.15~9b5b683f-r1 | ISC | Text | 1/0 | MIT | Retain applicable authorship, permission and disclaimer text. |
| libmbedtls21 | 3.6.8-r1 | GPL-2.0-or-later | Scope | 2/0 | GPL, Apache | Identify the selected upstream licensing route and retain exceptions. |
| libmnl0 | 1.0.5-r1 | LGPL-2.1+ | Text | 1/0 | GPL | Map installed objects to build scripts, patches and corresponding source. Verify relinking and replacement rights. |
| libnftnl11 | 1.3.1-r1 | GPL-2.0-or-later | Text | 1/0 | GPL | Map installed objects to build scripts, patches and corresponding source. |
| libnghttp2-14 | 1.70.0-r1 | MIT | Text | 2/0 | MIT | Retain applicable authorship, permission and disclaimer text. |
| libnl-tiny1 | 2025.12.02~40493a65-r1 | LGPL-2.1 | Index | 0/41 | GPL | Map installed objects to build scripts, patches and corresponding source. Verify relinking and replacement rights. Inspect individual grants, including unmarked files. |
| libopenssl3 | 3.5.10-r1 | Apache-2.0 | Text | 3/0 | GPL, Apache | Retain license, relevant NOTICE and change attribution. |
| libpcre2 | 10.47-r1 | BSD-3-Clause | Text | 4/0 | BSD | Retain applicable authorship, permission and disclaimer text. |
| libpthread | 1.2.5-r5 | GPL-3.0-with-GCC-exception | Scope | 1/0 | MIT | musl COPYRIGHT specifies MIT with component exceptions. Do not rely on inherited GCC metadata. |
| librrd1 | 1.0.50-r7 | GPL-2.0-or-later | Text | 2/0 | GPL | Map installed objects to build scripts, patches and corresponding source. |
| librt | 1.2.5-r5 | GPL-3.0-with-GCC-exception | Scope | 1/0 | MIT | musl COPYRIGHT specifies MIT with component exceptions. Do not rely on inherited GCC metadata. |
| libubox20260213 | 2026.11.02~ff13b89e-r1 | ISC | Text | 1/0 | ISC | Retain applicable authorship, permission and disclaimer text. |
| libubus20251202 | 2026.06.28~24864e78-r2 | LGPL-2.1 | Text | 1/0 | ISC | Map installed objects to build scripts, patches and corresponding source. Verify relinking and replacement rights. |
| libuci20250120 | 2025.12.02~66127cd7-r1 | LGPL-2.1 | Index | 0/18 | GPL | Map installed objects to build scripts, patches and corresponding source. Verify relinking and replacement rights. Inspect individual grants, including unmarked files. |
| libuclient20201210 | 2026.06.07~daad21fa-r2 | ISC | Index | 0/10 | — | Retain applicable authorship, permission and disclaimer text. Inspect individual grants, including unmarked files. |
| libucode20230711 | 2026.07.09~b885dd0f-r5 | ISC | Text | 3/0 | ISC | Retain applicable authorship, permission and disclaimer text. |
| libudebug | 2026.01.16~875e1a7a | GPL-2.0 | Text | 1/0 | ISC | Map installed objects to build scripts, patches and corresponding source. |
| libustream-mbedtls20201210 | 2026.03.01~99f1c0db-r2 | ISC | Index | 0/12 | — | Retain applicable authorship, permission and disclaimer text. Inspect individual grants, including unmarked files. |
| libuv1 | 1.48.0-r1 | MIT | Text | 3/0 | MIT | Retain applicable authorship, permission and disclaimer text. |
| libwebsockets-full | 4.4.1-r1 | MIT | Scope | 3/0 | MIT, BSD, Apache | MIT text contains third-party exceptions. Identify compiled third-party objects. |
| logd | 2025.10.30~6f78fa49-r1 | GPL-2.0 | Index | 0/10 | — | Map installed objects to build scripts, patches and corresponding source. Inspect individual grants, including unmarked files. |
| luci | 26.360.27089~eb5f9cd | Apache-2.0 | Index | 0/1 | Apache | Retain license, relevant NOTICE and change attribution. Inspect individual grants, including unmarked files. |
| luci-app-3ginfo-lite | 1.0.76-r20250609 | GPL-3.0 | Text | 1/0 | GPL | Map installed objects to build scripts, patches and corresponding source. Review 2 payload differences. |
| luci-app-argon-config | 3.2.2-r20261214 | Apache-2.0 | Text | 1/0 | Apache | Retain license, relevant NOTICE and change attribution. |
| luci-app-atcommands | 1.0.9-r20241111 | GPL-3.0 | Text | 2/0 | GPL | Map installed objects to build scripts, patches and corresponding source. |
| luci-app-firewall | 26.360.27089~eb5f9cd | Apache-2.0 | Index | 0/1 | Apache | Retain license, relevant NOTICE and change attribution. Inspect individual grants, including unmarked files. |
| luci-app-modemband | 1.0.31-r20260215 | MIT | Text | 1/0 | MIT | Retain applicable authorship, permission and disclaimer text. Review 1 payload differences. |
| luci-app-package-manager | 26.360.27089~eb5f9cd | Apache-2.0 | Index | 0/1 | Apache | Retain license, relevant NOTICE and change attribution. Inspect individual grants, including unmarked files. |
| luci-app-statistics | 26.360.27089~eb5f9cd | Apache-2.0 | Index | 0/37 | Apache | Retain license, relevant NOTICE and change attribution. Inspect individual grants, including unmarked files. |
| luci-app-ttyd | 26.360.27089~eb5f9cd | Apache-2.0 | Index | 0/1 | Apache | Retain license, relevant NOTICE and change attribution. Inspect individual grants, including unmarked files. |
| luci-base | 26.360.27089~eb5f9cd | Apache-2.0 | Index | 0/19 | Apache | Retain license, relevant NOTICE and change attribution. Inspect individual grants, including unmarked files. |
| luci-lib-uqr | 26.360.27089~eb5f9cd | MIT | Index | 0/1 | MIT | Retain applicable authorship, permission and disclaimer text. Inspect individual grants, including unmarked files. |
| luci-light | 26.360.27089~eb5f9cd | Apache-2.0 | Index | 0/1 | Apache | Retain license, relevant NOTICE and change attribution. Inspect individual grants, including unmarked files. |
| luci-mod-admin-full | 26.360.27089~eb5f9cd | Apache-2.0 | Index | 0/1 | Apache | Retain license, relevant NOTICE and change attribution. Inspect individual grants, including unmarked files. |
| luci-mod-dashboard | 26.360.27089~eb5f9cd | Apache-2.0 | Index | 0/1 | Apache | Retain license, relevant NOTICE and change attribution. Inspect individual grants, including unmarked files. |
| luci-mod-network | 26.360.27089~eb5f9cd | Apache-2.0 | Index | 0/1 | Apache | Retain license, relevant NOTICE and change attribution. Inspect individual grants, including unmarked files. |
| luci-mod-status | 26.360.27089~eb5f9cd | Apache-2.0 | Index | 0/3 | Apache | Retain license, relevant NOTICE and change attribution. Inspect individual grants, including unmarked files. |
| luci-mod-system | 26.360.27089~eb5f9cd | Apache-2.0 | Index | 0/1 | Apache | Retain license, relevant NOTICE and change attribution. Inspect individual grants, including unmarked files. |
| luci-proto-ipv6 | 26.360.27089~eb5f9cd | Apache-2.0 | Index | 0/1 | Apache | Retain license, relevant NOTICE and change attribution. Inspect individual grants, including unmarked files. |
| luci-proto-ncm | 26.360.27089~eb5f9cd | Apache-2.0 | Index | 0/1 | Apache | Retain license, relevant NOTICE and change attribution. Inspect individual grants, including unmarked files. |
| luci-proto-ppp | 26.360.27089~eb5f9cd | Apache-2.0 | Index | 0/1 | Apache | Retain license, relevant NOTICE and change attribution. Inspect individual grants, including unmarked files. |
| luci-theme-argon | 3.2.2-r20261214 | Apache-2.0 MIT | Scope | 1/0 | Apache | Apache text found. Map MIT assets and modified templates separately. Review 7 payload differences. |
| luci-theme-bootstrap | 26.360.27089~eb5f9cd | Apache-2.0 | Index | 0/4 | Apache | Retain license, relevant NOTICE and change attribution. Inspect individual grants, including unmarked files. |
| mtd | 27 | GPL-2.0+ | Index | 0/12 | GPL | Map installed objects to build scripts, patches and corresponding source. Inspect individual grants, including unmarked files. |
| netifd | 2026.02.26~cbb83a18-r2 | GPL-2.0 | Index | 0/42 | — | Map installed objects to build scripts, patches and corresponding source. Inspect individual grants, including unmarked files. |
| nftables-json | 1.1.6-r2 | GPL-2.0 | Text | 1/0 | GPL | Map installed objects to build scripts, patches and corresponding source. |
| odhcp6c | 2026.06.27~10a52220-r3 | GPL-2.0 | Text | 1/0 | GPL | Map installed objects to build scripts, patches and corresponding source. |
| odhcpd-ipv6only | 2026.12.14~f2d9ebda-r1 | GPL-2.0 | Text | 1/0 | GPL | Map installed objects to build scripts, patches and corresponding source. |
| openwrt-keyring | 2025.12.10~f0670054-r1 | GPL-2.0 | Scope | 0/0 | — | Identify permission for distributing public key material separately from build scripts. |
| procd | 2026.03.13~58eb263d-r2 | GPL-2.0 | Index | 0/66 | GPL | Map installed objects to build scripts, patches and corresponding source. Inspect individual grants, including unmarked files. |
| procd-seccomp | 2026.03.13~58eb263d-r2 | GPL-2.0 | Index | 0/66 | GPL | Map installed objects to build scripts, patches and corresponding source. Inspect individual grants, including unmarked files. |
| procd-ujail | 2026.03.13~58eb263d-r2 | GPL-2.0 | Index | 0/66 | GPL | Map installed objects to build scripts, patches and corresponding source. Inspect individual grants, including unmarked files. |
| px5g-mbedtls | 13 | LGPL-2.1 | Index | 0/2 | GPL | Map installed objects to build scripts, patches and corresponding source. Verify relinking and replacement rights. Inspect individual grants, including unmarked files. |
| rpcd | 2026.10.04~d99f703e-r1 | ISC | Index | 0/16 | GPL | Retain applicable authorship, permission and disclaimer text. Review 1 payload differences. Inspect individual grants, including unmarked files. |
| rpcd-mod-file | 2026.10.04~d99f703e-r1 | ISC | Index | 0/16 | GPL | Retain applicable authorship, permission and disclaimer text. Inspect individual grants, including unmarked files. |
| rpcd-mod-iwinfo | 2026.10.04~d99f703e-r1 | ISC | Index | 0/16 | GPL | Retain applicable authorship, permission and disclaimer text. Inspect individual grants, including unmarked files. |
| rpcd-mod-luci | 20240305-r1 | Apache-2.0 | Index | 0/2 | ISC, Apache | Retain license, relevant NOTICE and change attribution. Inspect individual grants, including unmarked files. |
| rpcd-mod-rrdns | 20170710 | Apache-2.0 | Index | 0/3 | ISC, Apache | Retain license, relevant NOTICE and change attribution. Inspect individual grants, including unmarked files. |
| rpcd-mod-ucode | 2026.10.04~d99f703e-r1 | ISC | Index | 0/16 | GPL | Retain applicable authorship, permission and disclaimer text. Inspect individual grants, including unmarked files. |
| rrdtool1 | 1.0.50-r7 | GPL-2.0-or-later | Text | 2/0 | GPL | Map installed objects to build scripts, patches and corresponding source. |
| sms-tool | 2025.08.23~491ffdb0-r1 | Apache-2.0 | Text | 1/0 | Apache | Retain license, relevant NOTICE and change attribution. |
| techdisk-lte-band-manager | 1.0.0-r2 | GPL-2.0-only | Scope | 0/0 | — | Check project authorship, imported scripts and matching GPL text. |
| ttyd | 1.7.7-r2 | MIT | Text | 1/0 | MIT | Retain applicable authorship, permission and disclaimer text. Review 1 payload differences. |
| ubi-utils | 2.3.0-r1 | GPLv2 | Text | 2/0 | GPL, MIT | Map installed objects to build scripts, patches and corresponding source. |
| ubox | 2025.10.30~6f78fa49-r1 | GPL-2.0 | Index | 0/10 | — | Map installed objects to build scripts, patches and corresponding source. Inspect individual grants, including unmarked files. |
| ubus | 2026.06.28~24864e78-r2 | LGPL-2.1 | Text | 1/0 | ISC | Map installed objects to build scripts, patches and corresponding source. Verify relinking and replacement rights. |
| ubusd | 2026.06.28~24864e78-r2 | LGPL-2.1 | Text | 1/0 | ISC | Map installed objects to build scripts, patches and corresponding source. Verify relinking and replacement rights. |
| uci | 2025.12.02~66127cd7-r1 | LGPL-2.1 | Index | 0/18 | GPL | Map installed objects to build scripts, patches and corresponding source. Verify relinking and replacement rights. Inspect individual grants, including unmarked files. |
| uclient-fetch | 2026.06.07~daad21fa-r2 | ISC | Index | 0/10 | — | Retain applicable authorship, permission and disclaimer text. Inspect individual grants, including unmarked files. |
| ucode | 2026.07.09~b885dd0f-r5 | ISC | Text | 3/0 | ISC | Retain applicable authorship, permission and disclaimer text. |
| ucode-mod-digest | 2026.07.09~b885dd0f-r5 | ISC | Text | 3/0 | ISC | Retain applicable authorship, permission and disclaimer text. |
| ucode-mod-fs | 2026.07.09~b885dd0f-r5 | ISC | Text | 3/0 | ISC | Retain applicable authorship, permission and disclaimer text. |
| ucode-mod-html | 1 | ISC | Index | 0/1 | ISC | Retain applicable authorship, permission and disclaimer text. Inspect individual grants, including unmarked files. |
| ucode-mod-log | 2026.07.09~b885dd0f-r5 | ISC | Text | 3/0 | ISC | Retain applicable authorship, permission and disclaimer text. |
| ucode-mod-math | 2026.07.09~b885dd0f-r5 | ISC | Text | 3/0 | ISC | Retain applicable authorship, permission and disclaimer text. |
| ucode-mod-nl80211 | 2026.07.09~b885dd0f-r5 | ISC | Text | 3/0 | ISC | Retain applicable authorship, permission and disclaimer text. |
| ucode-mod-rtnl | 2026.07.09~b885dd0f-r5 | ISC | Text | 3/0 | ISC | Retain applicable authorship, permission and disclaimer text. |
| ucode-mod-ubus | 2026.07.09~b885dd0f-r5 | ISC | Text | 3/0 | ISC | Retain applicable authorship, permission and disclaimer text. |
| ucode-mod-uci | 2026.07.09~b885dd0f-r5 | ISC | Text | 3/0 | ISC | Retain applicable authorship, permission and disclaimer text. |
| ucode-mod-uloop | 2026.07.09~b885dd0f-r5 | ISC | Text | 3/0 | ISC | Retain applicable authorship, permission and disclaimer text. |
| uhttpd | 2026.11.05~93b05e0b-r3 | ISC | Index | 0/21 | GPL | Retain applicable authorship, permission and disclaimer text. Review 1 payload differences. Inspect individual grants, including unmarked files. |
| uhttpd-mod-ubus | 2026.11.05~93b05e0b-r3 | ISC | Index | 0/21 | GPL | Retain applicable authorship, permission and disclaimer text. Inspect individual grants, including unmarked files. |
| uqmi | 2025.07.30~7914da43-r2 | GPL-2.0 | Index | 0/72 | — | Map installed objects to build scripts, patches and corresponding source. Inspect individual grants, including unmarked files. |
| urandom-seed | 3 | GPL-2.0-only | Index | 0/0 | — | Map installed objects to build scripts, patches and corresponding source. Inspect individual grants, including unmarked files. |
| urngd | 2025.10.03~f17e33d9-r1 | GPL-2.0 BSD-3-Clause | Text | 3/0 | GPL, BSD | Map installed objects to build scripts, patches and corresponding source. Determine license choice or cumulative scope. |
| usign | 2025.10.03~c4c72b1b-r1 | ISC | Index | 0/13 | — | Retain applicable authorship, permission and disclaimer text. Inspect individual grants, including unmarked files. |
| wget-ssl | 1.25.0-r3 | GPL-3.0-or-later | Text | 1/0 | GPL | Map installed objects to build scripts, patches and corresponding source. |
| wifi-scripts | 1.0-r2 | GPL-2.0 | Index | 0/1 | GPL | Map installed objects to build scripts, patches and corresponding source. Inspect individual grants, including unmarked files. |
| wireless-regdb | 2026.09.03-r1 | ISC | Scope | 2/0 | ISC | Check signed database, signing keys and regulatory data terms separately. |
| wpad-basic-mbedtls | 2025.08.26~ca266cc2-r11 | BSD-3-Clause | Text | 1/0 | — | Retain applicable authorship, permission and disclaimer text. |
| wwan | 2019.04.29-r6 | GPL-2.0 | Index | 0/0 | — | Map installed objects to build scripts, patches and corresponding source. Inspect individual grants, including unmarked files. |
| zlib | 1.3.2-r2 | Zlib | Text | 3/0 | MIT | Retain applicable authorship, permission and disclaimer text. |
