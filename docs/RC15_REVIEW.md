# RC15 candidate review

**Release clearance pending.** [Build 50465363845](https://github.com/MadhukaH/CeylonWRT/actions/runs/50465363845) used commit `d3711db`. All seven files matched the artifact checksum list. The sysupgrade image SHA-256 is `6740d6d494cce87826263c233ee5c9c980e4fb35f9f4fcfa3a8fa0f69c800ba0`.

## Hardware observations

One S12 PRO retained settings across the RC14 upgrade. After a power cycle the LT72-A returned a zero mask. The restore service reapplied B3, B8 and B40 on attempt one. AcT 7 and an active LTE_4 interface confirmed LTE service. This does not force LTE-only operation. The project owner waived the 24-hour test due to limited LTE coverage. Of the first five samples, four passed LAN ping and certificate fingerprint checks. One missed ping coincided with a TLS timeout. The next sample succeeded. The cause is unknown. Continuous LTE availability remains unmeasured. Repeat cold boots and [hardware acceptance](HARDWARE_ACCEPTANCE.md) remain outstanding.

The retained certificate lacked the LAN IP in its subject alternative names. Check [local HTTPS](LOCAL-HTTPS.md) independently of network reachability.

## Source review queue

The [199-package inventory](RC15_INVENTORY.md) records candidate references. All 453 regular files in the RC14 and RC15 SDK source archives matched by path and SHA-256. The separately versioned project tree changed, including the band manager. The SDK comparison does not cover compiled packages.

The 18 changed recipe declarations comprise 16 Apache-2.0, one MIT (luci-lib-uqr) and one GPL-2.0 (dnsmasq).

The installed manifest matched all 199 RC15 package names and versions. Comparing its `package-manifest.txt` (SHA-256 `131cf715a15e5c67bda415a53447018118acb3dfa840a7ed796bf1d1671e5c56`) with the [RC14 source map](../config/rc14-source-map.json) found 181 identical name/version pairs and 18 version changes. No package names were added or removed.

| Package | RC14 | RC15 |
| --- | --- | --- |
| dnsmasq | 2.93-r5 | 2.93-r6 |
| luci | 26.345.78775~a82301f | 26.351.65177~4574ce5 |
| luci-app-firewall | 26.345.78775~a82301f | 26.351.65177~4574ce5 |
| luci-app-package-manager | 26.345.78775~a82301f | 26.351.65177~4574ce5 |
| luci-app-statistics | 26.345.78775~a82301f | 26.351.65177~4574ce5 |
| luci-app-ttyd | 26.345.78775~a82301f | 26.351.65177~4574ce5 |
| luci-base | 26.345.78775~a82301f | 26.351.65177~4574ce5 |
| luci-lib-uqr | 26.345.78775~a82301f | 26.351.65177~4574ce5 |
| luci-light | 26.345.78775~a82301f | 26.351.65177~4574ce5 |
| luci-mod-admin-full | 26.345.78775~a82301f | 26.351.65177~4574ce5 |
| luci-mod-dashboard | 26.345.78775~a82301f | 26.351.65177~4574ce5 |
| luci-mod-network | 26.345.78775~a82301f | 26.351.65177~4574ce5 |
| luci-mod-status | 26.345.78775~a82301f | 26.351.65177~4574ce5 |
| luci-mod-system | 26.345.78775~a82301f | 26.351.65177~4574ce5 |
| luci-proto-ipv6 | 26.345.78775~a82301f | 26.351.65177~4574ce5 |
| luci-proto-ncm | 26.345.78775~a82301f | 26.351.65177~4574ce5 |
| luci-proto-ppp | 26.345.78775~a82301f | 26.351.65177~4574ce5 |
| luci-theme-bootstrap | 26.345.78775~a82301f | 26.351.65177~4574ce5 |

Obtain matching recipes, source archives and notices for the changed packages. Recheck all 199 against the actual build inputs, including SDK patches and the [cgi-io notice review](RC14_RELEASE_DECISION.md). Matching versions alone cannot establish binary provenance. Assemble and verify the candidate source bundle and bind any new decision to its digest and build commit. Existing approval covers RC14 only.

## cgi-io clarification

The [upstream discussion](https://github.com/openwrt/packages/issues/31846#issuecomment-7863433762) identifies `31cb3c89` as a cgi-io source revision. Check the separate packaging feed against the target release. A [follow-up](https://github.com/openwrt/packages/issues/31846#issuecomment-7864246604) distinguishes the Makefile header from the package license field. [PR 31853](https://github.com/openwrt/packages/pull/31853) was open at review time. Preserve the ISC and MIT file notices and the recipe declaration while the combined license expression awaits clarification.
