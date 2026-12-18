# Third-Party Licenses & Attribution

TechDisk WRT – Home LTE Edition builds upon OpenWrt and independent open-source components. TechDisk WRT **does not relicense** any third-party component; all upstream copyright notices and original licenses are preserved verbatim. Verbatim texts for `Apache-2.0`, `GPL-3.0`, and `MIT` are stored under [licenses/](licenses/README.md), and original TechDisk WRT code is licensed under `GPL-2.0-only` ([LICENSE](LICENSE)).

> **Binary Hardware Firmware Distinction:** While all TechDisk WRT scripts, OpenWrt core software, LuCI, and bundled user-space applications are open-source licensed, hardware Wi-Fi RF firmware blobs distributed via OpenWrt (`mt76` / `linux-firmware`) are governed by MediaTek's redistributable binary firmware license rather than an OSI open-source license.

The [MediaTek/Ralink firmware notice](licenses/MediaTek-Ralink-firmware.txt)
applies to the MT7603 and MT7662 binary files included in RC14.
The [RC14 inventory](docs/RC14_LICENSE_INVENTORY.md) records package-level
source references and outstanding review work.

## Component License Inventory (OpenWrt `25.12.6` Target Baseline)

| Component | Source URL | Pinned Revision / Version | Copyright Holder / Maintainer | Original License | Modified by TechDisk WRT? | Redistribution & Source Notes |
|---|---|---|---|---|---|---|
| **TechDisk WRT Original Code & LTE Band Manager** | https://github.com/MadhukaH/CeylonWRT | `v1.0.0-dev` (`packages/techdisk-lte-band-manager/`) | TechDisk | `GPL-2.0-only` | Original clean-room work (`PROVIDES:=modemband`, replaces `obsy/modemband`) | Full source in Git repo + `corresponding-source.tar.gz` |
| **OpenWrt Base System & ImageBuilder** | https://github.com/openwrt/openwrt | `v25.12.6` (`r33311-981c978eff`) | OpenWrt Contributors | `GPL-2.0-only` (mixed per-package) | Unmodified kernel/DTS; curated package list & `uci-defaults` | Official OpenWrt 25.12.6 release sources & GPG-verified feeds |
| **Linux Kernel** | https://www.kernel.org / OpenWrt `v25.12.6` | `6.12.112` | Linux Kernel Contributors | `GPL-2.0-only` | Unmodified official OpenWrt binary kernel | Official OpenWrt 25.12.6 kernel source archive |
| **LuCI Web Interface & Dashboard** | https://github.com/openwrt/luci | `openwrt-25.12` (`26.345.78775~a82301f`) | The LuCI Team | `Apache-2.0` | Unmodified in `25.12.6` | Preserve `licenses/Apache-2.0.txt` notice |
| **mt76 Wireless Drivers & Firmware** | https://github.com/openwrt/mt76 / `linux-firmware` | `6.12.112.2026.03.19~39c960c3-r3` | Felix Fietkau / MediaTek | Driver: `ISC` / `GPL-2.0-only`; Binary Wi-Fi firmware: **Redistributable MediaTek binary firmware license** | Unmodified official OpenWrt kmods | Redistributable per `linux-firmware`; explicitly distinguished from OSI open-source code |
| **Argon Theme & Config** | https://github.com/jerrykuku/luci-theme-argon | `v3.2.2` (`435760b1b4ae223a56acb6814718271e82d12964`) | Jerrykuku | `Apache-2.0` and `MIT` | TechDisk adds local CSS, logo and head metadata overrides | Preserve `Apache-2.0` / `MIT` notices; locally bundled icons/fonts |
| **collectd** | https://github.com/collectd/collectd & https://github.com/openwrt/packages | `5.12.3` (`eea195a6e57b8a2558d287c54f43dc0e1bbd8092`) | Florian Forster & collectd contributors / OpenWrt packages | `MIT` and `GPL-2.0-or-later` | Rebuilt from pinned OpenWrt 25.12 source via official SDK (omitting broken `mqtt` plugin) | Corresponding source recipe & SDK config included |
| **ttyd** | https://github.com/tsl0922/ttyd | `1.7.7-r1` | Shuanglei Tao | `MIT` | Unmodified official OpenWrt package | Preserve `licenses/MIT.txt` notice |
| **sms-tool** | https://github.com/obsy/sms_tool / OpenWrt packages | `2025.08.23~491ffdb0-r1` | Cezary Jackiewicz | `GPL-2.0-only` | Unmodified official OpenWrt package | Official OpenWrt source |
| **comgt / comgt-ncm** | OpenWrt `v25.12.6` | `0.32-r37` | Paul Hardwick / OpenWrt | `GPL-2.0-or-later` | Unmodified official OpenWrt package | Official OpenWrt source |
| **luci-app-3ginfo-lite** | https://github.com/4IceG/luci-app-3ginfo-lite & `4IceG/Modem-extras-apk` | `1.0.77-r20260215` (source `060026c1c7f2`, APK repo `2e49ffffb664`) | Rafał Wabik (IceG) & Cezary Jackiewicz | `GPL-3.0-only` | Unified patches (`patches/luci-app-3ginfo-lite/`) + original `17824055` modem script | `licenses/GPL-3.0.txt` + modified patches in `corresponding-source.tar.gz` |
| **luci-app-atcommands** | https://github.com/4IceG/luci-app-atcommands | `1.0.9` (`5bc400c523c9331b19761d3ef95624e244161eb3`) | Rafał Wabik (IceG) | `GPL-3.0-only` | Built via SDK with RFC 8259 JSON fix (`patches/luci-app-atcommands/`) | `licenses/GPL-3.0.txt` + modified patch in `corresponding-source.tar.gz` |
| **luci-app-modemband** | https://github.com/4IceG/luci-app-modemband & `4IceG/Modem-extras-apk` | `1.0.32-r20260508` (source `9d2477269726`, APK repo `2e49ffffb664`) | Rafał Wabik (IceG) | `MIT` | Unified LTE-only menu patch (`patches/luci-app-modemband/`); paired with `techdisk-lte-band-manager` (`GPL-2.0-only`) | Preserve `licenses/MIT.txt` notice |
| **Core Networking & Crypto Libraries** | OpenWrt `v25.12.6` (`dnsmasq`, `dropbear`, `firewall4`, `mbedtls`, `openssl3`, `curl`, `wget-ssl`, `rrdtool1`, `busybox`, `coreutils`, `util-linux/flock`) | Pinned `25.12.6` feeds | Respective upstream authors | `GPL-2.0`, `GPL-3.0`, `MIT`, `Apache-2.0`, `BSD` | Unmodified official OpenWrt packages | Official OpenWrt 25.12.6 feed sources |

## License Resolution Summary

- **Resolved `obsy/modemband` Ambiguity:** TechDisk WRT replaces `obsy/modemband` with its own `GPL-2.0-only` package (`packages/techdisk-lte-band-manager/`, `PROVIDES:=modemband`). Other component source and license review remains open. See [SOURCE_AVAILABILITY.md](SOURCE_AVAILABILITY.md).
- **Aggregate Distribution:** Combining `GPL-2.0-only` shell scripts with standalone `GPL-3.0-only` LuCI web packages (`luci-app-3ginfo-lite`, `luci-app-atcommands`) on the same filesystem constitutes aggregate distribution of independent user-space tools with zero static/dynamic linking between them.
