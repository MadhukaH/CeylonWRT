# RC21 package review

[Build 50732352301](https://github.com/MadhukaH/CeylonWRT/actions/runs/50732352301) · [APK hashes and identities](RC21_BINARY_PROVENANCE.json)

The license column shows APK metadata. For three empty declarations the upstream notices supply the label. Preserve the source notices, including mixed-license files and the separate MediaTek notice. For cgi-io preserve the ISC and MIT notices together with the recipe declaration. The [upstream question](https://github.com/openwrt/packages/issues/31846) tracks the licensing question.

The signed feed revisions are base b5d9aadb, packages 68f46d5b and LuCI 5e806288. The target uses OpenWrt 981c978eff. The SDK and project inputs are separate. These references do not establish exact compiler inputs.

| Package | Version | License or source notice | Origin |
| --- | --- | --- | --- |
| apk-mbedtls | 3.0.5-r3 | GPL-2.0-only | base |
| base-files | 1718~981c978eff | GPL-2.0 | target |
| busybox | 1.37.0-r8 | GPL-2.0 | base |
| ca-bundle | 20261130-r1 | GPL-2.0-or-later MPL-2.0 | base |
| cgi-io | 2026.07.21~31cb3c89-r1 | GPL-2.0-or-later (recipe), ISC and MIT (files) | packages |
| chat | 2.5.2-r5 | BSD-4-Clause | base |
| collectd | 5.12.3-r1 | MIT GPL-2.0-or-later | SDK |
| collectd-mod-cpu | 5.12.3-r1 | MIT GPL-2.0-or-later | SDK |
| collectd-mod-interface | 5.12.3-r1 | MIT GPL-2.0-or-later | SDK |
| collectd-mod-iwinfo | 5.12.3-r1 | MIT GPL-2.0-or-later | SDK |
| collectd-mod-load | 5.12.3-r1 | MIT GPL-2.0-or-later | SDK |
| collectd-mod-memory | 5.12.3-r1 | MIT GPL-2.0-or-later | SDK |
| collectd-mod-network | 5.12.3-r1 | MIT GPL-2.0-or-later | SDK |
| collectd-mod-rrdtool | 5.12.3-r1 | MIT GPL-2.0-or-later | SDK |
| collectd-mod-uptime | 5.12.3-r1 | MIT GPL-2.0-or-later | SDK |
| comgt | 0.32-r37 | GPL-2.0+ | target |
| comgt-ncm | 0.32-r37 | GPL-2.0+ | target |
| coreutils | 9.9-r2 | GPL-3.0-or-later | packages |
| coreutils-timeout | 9.9-r2 | GPL-3.0-or-later | packages |
| curl | 8.23.0-r1 | MIT | packages |
| dnsmasq | 2.93-r6 | GPL-2.0 | base |
| dropbear | 2025.89-r3 | MIT | target |
| firewall4 | 2025.03.17~b6e51575-r2 | ISC | base |
| flock | 2.41.5-r1 | MIT | base |
| fstools | 2026.05.23~16718b6e-r1 | GPL-2.0 | target |
| fwtool | 2025.10.03~04cd252e-r1 | GPL-2.0 | target |
| getrandom | 2025.10.30~6f78fa49-r1 | GPL-2.0 | base |
| hostapd-common | 2025.08.26~ca266cc2-r10 | BSD-3-Clause | base |
| iw | 6.17-r1 | GPL-2.0 | base |
| jansson4 | 2.14.1-r1 | MIT | base |
| jshn | 2026.11.02~ff13b89e-r1 | ISC | base |
| jsonfilter | 2026.03.16~b9034210-r1 | ISC | base |
| kernel | 6.12.112~aa81475ddbdbcc69877f69037ae40cd8-r1 | GPL-2.0-only | target |
| kmod-cfg80211 | 6.12.112.6.18.55-r2 | GPL-2.0-only | target |
| kmod-crypto-aead | 6.12.112-r1 | GPL-2.0-only | target |
| kmod-crypto-authenc | 6.12.112-r1 | GPL-2.0-only | target |
| kmod-crypto-ccm | 6.12.112-r1 | GPL-2.0-only | target |
| kmod-crypto-cmac | 6.12.112-r1 | GPL-2.0-only | target |
| kmod-crypto-crc32c | 6.12.112-r1 | GPL-2.0-only | target |
| kmod-crypto-ctr | 6.12.112-r1 | GPL-2.0-only | target |
| kmod-crypto-des | 6.12.112-r1 | GPL-2.0-only | target |
| kmod-crypto-gcm | 6.12.112-r1 | GPL-2.0-only | target |
| kmod-crypto-geniv | 6.12.112-r1 | GPL-2.0-only | target |
| kmod-crypto-gf128 | 6.12.112-r1 | GPL-2.0-only | target |
| kmod-crypto-ghash | 6.12.112-r1 | GPL-2.0-only | target |
| kmod-crypto-hash | 6.12.112-r1 | GPL-2.0-only | target |
| kmod-crypto-hmac | 6.12.112-r1 | GPL-2.0-only | target |
| kmod-crypto-hw-eip93 | 6.12.112-r1 | GPL-2.0-only | target |
| kmod-crypto-manager | 6.12.112-r1 | GPL-2.0-only | target |
| kmod-crypto-md5 | 6.12.112-r1 | GPL-2.0-only | target |
| kmod-crypto-null | 6.12.112-r1 | GPL-2.0-only | target |
| kmod-crypto-rng | 6.12.112-r1 | GPL-2.0-only | target |
| kmod-crypto-seqiv | 6.12.112-r1 | GPL-2.0-only | target |
| kmod-crypto-sha1 | 6.12.112-r1 | GPL-2.0-only | target |
| kmod-crypto-sha256 | 6.12.112-r1 | GPL-2.0-only | target |
| kmod-crypto-sha3 | 6.12.112-r1 | GPL-2.0-only | target |
| kmod-crypto-sha512 | 6.12.112-r1 | GPL-2.0-only | target |
| kmod-gpio-button-hotplug | 6.12.112-r5 | GPL-2.0 | target |
| kmod-leds-gpio | 6.12.112-r1 | GPL-2.0-only | target |
| kmod-lib-crc32c | 6.12.112-r1 | GPL-2.0-only | target |
| kmod-mac80211 | 6.12.112.6.18.55-r2 | GPL-2.0-only | target |
| kmod-mii | 6.12.112-r1 | GPL-2.0-only | target |
| kmod-mt76-core | 6.12.112.2026.03.19~39c960c3-r3 | BSD-3-Clause-Clear | target |
| kmod-mt7603 | 6.12.112.2026.03.19~39c960c3-r3 | BSD-3-Clause-Clear | target |
| kmod-mt76x02-common | 6.12.112.2026.03.19~39c960c3-r3 | BSD-3-Clause-Clear | target |
| kmod-mt76x2 | 6.12.112.2026.03.19~39c960c3-r3 | BSD-3-Clause-Clear | target |
| kmod-mt76x2-common | 6.12.112.2026.03.19~39c960c3-r3 | BSD-3-Clause-Clear | target |
| kmod-nf-conntrack | 6.12.112-r1 | GPL-2.0-only | target |
| kmod-nf-conntrack6 | 6.12.112-r1 | GPL-2.0-only | target |
| kmod-nf-flow | 6.12.112-r1 | GPL-2.0-only | target |
| kmod-nf-log | 6.12.112-r1 | GPL-2.0-only | target |
| kmod-nf-log6 | 6.12.112-r1 | GPL-2.0-only | target |
| kmod-nf-nat | 6.12.112-r1 | GPL-2.0-only | target |
| kmod-nf-reject | 6.12.112-r1 | GPL-2.0-only | target |
| kmod-nf-reject6 | 6.12.112-r1 | GPL-2.0-only | target |
| kmod-nfnetlink | 6.12.112-r1 | GPL-2.0-only | target |
| kmod-nft-core | 6.12.112-r1 | GPL-2.0-only | target |
| kmod-nft-fib | 6.12.112-r1 | GPL-2.0-only | target |
| kmod-nft-nat | 6.12.112-r1 | GPL-2.0-only | target |
| kmod-nft-offload | 6.12.112-r1 | GPL-2.0-only | target |
| kmod-nls-base | 6.12.112-r1 | GPL-2.0-only | target |
| kmod-usb-common | 6.12.112-r1 | GPL-2.0-only | target |
| kmod-usb-core | 6.12.112-r1 | GPL-2.0-only | target |
| kmod-usb-net | 6.12.112-r1 | GPL-2.0-only | target |
| kmod-usb-net-cdc-ether | 6.12.112-r1 | GPL-2.0-only | target |
| kmod-usb-net-cdc-ncm | 6.12.112-r1 | GPL-2.0-only | target |
| kmod-usb-net-huawei-cdc-ncm | 6.12.112-r1 | GPL-2.0-only | target |
| kmod-usb-net-qmi-wwan | 6.12.112-r1 | GPL-2.0-only | target |
| kmod-usb-serial | 6.12.112-r1 | GPL-2.0-only | target |
| kmod-usb-serial-option | 6.12.112-r1 | GPL-2.0-only | target |
| kmod-usb-serial-wwan | 6.12.112-r1 | GPL-2.0-only | target |
| kmod-usb-wdm | 6.12.112-r1 | GPL-2.0-only | target |
| kmod-usb-xhci-hcd | 6.12.112-r1 | GPL-2.0-only | target |
| kmod-usb-xhci-mtk | 6.12.112-r1 | GPL-2.0-only | target |
| kmod-usb3 | 6.12.112-r1 | GPL-2.0-only | target |
| libatomic1 | 14.3.0-r5 | GPL-3.0-with-GCC-exception | target |
| libblobmsg-json20260213 | 2026.11.02~ff13b89e-r1 | ISC | base |
| libc | 1.2.5-r5 | GPL-3.0-with-GCC-exception | target |
| libcap | 2.69-r1 | GPL-2.0-only | base |
| libcurl4 | 8.23.0-r1 | MIT | packages |
| libgcc1 | 14.3.0-r5 | GPL-3.0-with-GCC-exception | target |
| libiwinfo-data | 2026.12.16~fddb8642-r1 | GPL-2.0 | base |
| libiwinfo20230701 | 2026.12.16~fddb8642-r1 | GPL-2.0 | base |
| libjson-c5 | 0.18-r1 | MIT | base |
| libjson-script20260213 | 2026.11.02~ff13b89e-r1 | ISC | base |
| libltdl7 | 2.5.4-r1 | GPL-2.0+ | base |
| liblucihttp-ucode | 2023.03.15~9b5b683f-r1 | ISC | luci |
| liblucihttp0 | 2023.03.15~9b5b683f-r1 | ISC | luci |
| libmbedtls21 | 3.6.8-r1 | GPL-2.0-or-later | base |
| libmnl0 | 1.0.5-r1 | LGPL-2.1+ | base |
| libnftnl11 | 1.3.1-r1 | GPL-2.0-or-later | base |
| libnghttp2-14 | 1.70.0-r1 | MIT | packages |
| libnl-tiny1 | 2025.12.02~40493a65-r1 | LGPL-2.1 | base |
| libopenssl3 | 3.5.10-r1 | Apache-2.0 | base |
| libpcre2 | 10.47-r1 | BSD-3-Clause | base |
| libpthread | 1.2.5-r5 | GPL-3.0-with-GCC-exception | target |
| librrd1 | 1.0.50-r7 | GPL-2.0-or-later | packages |
| librt | 1.2.5-r5 | GPL-3.0-with-GCC-exception | target |
| libubox20260213 | 2026.11.02~ff13b89e-r1 | ISC | base |
| libubus20251202 | 2026.06.28~24864e78-r2 | LGPL-2.1 | base |
| libuci20250120 | 2025.12.02~66127cd7-r1 | LGPL-2.1 | base |
| libuclient20201210 | 2026.06.07~daad21fa-r2 | ISC | base |
| libucode20230711 | 2026.07.09~b885dd0f-r5 | ISC | base |
| libudebug | 2026.01.16~875e1a7a | GPL-2.0 | base |
| libustream-mbedtls20201210 | 2026.03.01~99f1c0db-r2 | ISC | base |
| libuv1 | 1.48.0-r1 | MIT | packages |
| libwebsockets-full | 4.4.1-r1 | MIT | packages |
| logd | 2025.10.30~6f78fa49-r1 | GPL-2.0 | base |
| luci | 26.354.05746~5e80628 | Apache-2.0 | luci |
| luci-app-3ginfo-lite | 1.0.76-r20250609 | GPL-3.0 (upstream notice) | SDK |
| luci-app-argon-config | 3.2.2-r20261214 | Apache-2.0 | SDK |
| luci-app-atcommands | 1.0.9-r20241111 | GPL-3.0 (upstream notice) | SDK |
| luci-app-firewall | 26.354.05746~5e80628 | Apache-2.0 | luci |
| luci-app-modemband | 1.0.31-r20260215 | MIT (upstream notice) | SDK |
| luci-app-package-manager | 26.354.05746~5e80628 | Apache-2.0 | luci |
| luci-app-statistics | 26.354.05746~5e80628 | Apache-2.0 | luci |
| luci-app-ttyd | 26.354.05746~5e80628 | Apache-2.0 | luci |
| luci-base | 26.354.05746~5e80628 | Apache-2.0 | luci |
| luci-lib-uqr | 26.354.05746~5e80628 | MIT | luci |
| luci-light | 26.354.05746~5e80628 | Apache-2.0 | luci |
| luci-mod-admin-full | 26.354.05746~5e80628 | Apache-2.0 | luci |
| luci-mod-dashboard | 26.354.05746~5e80628 | Apache-2.0 | luci |
| luci-mod-network | 26.354.05746~5e80628 | Apache-2.0 | luci |
| luci-mod-status | 26.354.05746~5e80628 | Apache-2.0 | luci |
| luci-mod-system | 26.354.05746~5e80628 | Apache-2.0 | luci |
| luci-proto-ipv6 | 26.354.05746~5e80628 | Apache-2.0 | luci |
| luci-proto-ncm | 26.354.05746~5e80628 | Apache-2.0 | luci |
| luci-proto-ppp | 26.354.05746~5e80628 | Apache-2.0 | luci |
| luci-theme-argon | 3.2.2-r20261214 | Apache-2.0 MIT | SDK |
| luci-theme-bootstrap | 26.354.05746~5e80628 | Apache-2.0 | luci |
| mtd | 27 | GPL-2.0+ | target |
| netifd | 2026.02.26~cbb83a18-r2 | GPL-2.0 | base |
| nftables-json | 1.1.6-r2 | GPL-2.0 | base |
| odhcp6c | 2026.06.27~10a52220-r3 | GPL-2.0 | base |
| odhcpd-ipv6only | 2026.12.14~f2d9ebda-r1 | GPL-2.0 | base |
| openwrt-keyring | 2025.12.10~f0670054-r1 | GPL-2.0 | base |
| procd | 2026.03.13~58eb263d-r2 | GPL-2.0 | base |
| procd-seccomp | 2026.03.13~58eb263d-r2 | GPL-2.0 | base |
| procd-ujail | 2026.03.13~58eb263d-r2 | GPL-2.0 | base |
| px5g-mbedtls | 13 | LGPL-2.1 | base |
| rpcd | 2026.10.04~d99f703e-r1 | ISC | base |
| rpcd-mod-file | 2026.10.04~d99f703e-r1 | ISC | base |
| rpcd-mod-iwinfo | 2026.10.04~d99f703e-r1 | ISC | base |
| rpcd-mod-luci | 20240305-r1 | Apache-2.0 | luci |
| rpcd-mod-rrdns | 20170710 | Apache-2.0 | luci |
| rpcd-mod-ucode | 2026.10.04~d99f703e-r1 | ISC | base |
| rrdtool1 | 1.0.50-r7 | GPL-2.0-or-later | packages |
| sms-tool | 2025.08.23~491ffdb0-r1 | Apache-2.0 | packages |
| techdisk-lte-band-manager | 1.0.0-r2 | GPL-2.0-only | SDK |
| ttyd | 1.7.7-r1 | MIT | packages |
| ubi-utils | 2.3.0-r1 | GPLv2 | target |
| ubox | 2025.10.30~6f78fa49-r1 | GPL-2.0 | base |
| ubus | 2026.06.28~24864e78-r2 | LGPL-2.1 | base |
| ubusd | 2026.06.28~24864e78-r2 | LGPL-2.1 | base |
| uci | 2025.12.02~66127cd7-r1 | LGPL-2.1 | base |
| uclient-fetch | 2026.06.07~daad21fa-r2 | ISC | base |
| ucode | 2026.07.09~b885dd0f-r5 | ISC | base |
| ucode-mod-digest | 2026.07.09~b885dd0f-r5 | ISC | base |
| ucode-mod-fs | 2026.07.09~b885dd0f-r5 | ISC | base |
| ucode-mod-html | 1 | ISC | luci |
| ucode-mod-log | 2026.07.09~b885dd0f-r5 | ISC | base |
| ucode-mod-math | 2026.07.09~b885dd0f-r5 | ISC | base |
| ucode-mod-nl80211 | 2026.07.09~b885dd0f-r5 | ISC | base |
| ucode-mod-rtnl | 2026.07.09~b885dd0f-r5 | ISC | base |
| ucode-mod-ubus | 2026.07.09~b885dd0f-r5 | ISC | base |
| ucode-mod-uci | 2026.07.09~b885dd0f-r5 | ISC | base |
| ucode-mod-uloop | 2026.07.09~b885dd0f-r5 | ISC | base |
| uhttpd | 2026.11.05~93b05e0b-r3 | ISC | base |
| uhttpd-mod-ubus | 2026.11.05~93b05e0b-r3 | ISC | base |
| uqmi | 2025.07.30~7914da43-r2 | GPL-2.0 | target |
| urandom-seed | 3 | GPL-2.0-only | base |
| urngd | 2025.10.03~f17e33d9-r1 | GPL-2.0 BSD-3-Clause | base |
| usign | 2025.10.03~c4c72b1b-r1 | ISC | base |
| wget-ssl | 1.25.0-r3 | GPL-3.0-or-later | packages |
| wifi-scripts | 1.0-r2 | GPL-2.0 | base |
| wireless-regdb | 2026.09.03-r1 | ISC | base |
| wpad-basic-mbedtls | 2025.08.26~ca266cc2-r10 | BSD-3-Clause | base |
| wwan | 2019.04.29-r6 | GPL-2.0 | base |
| zlib | 1.3.2-r2 | Zlib | base |
