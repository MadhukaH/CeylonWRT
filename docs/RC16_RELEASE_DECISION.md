# RC16 source and redistribution review

## Decision

Approve RC16 for pre-release source and package clearance under the same notice-preservation conditions as RC14. Publication remains a separate manual action.

## Scope

This engineering decision covers only the Home LTE Edition test candidate for TOZED ZLT S12 PRO from [build 50521920235](https://github.com/MadhukaH/CeylonWRT/actions/runs/50521920235), commit `0364147ec36a0e8cc68d5ef849cc330755988bed`. The sysupgrade image SHA-256 is `b16369e9d674df0c22d8a637f3d4b789ca39930c368aa64f1aae711c0247edb0`.

The [source run](https://github.com/MadhukaH/CeylonWRT/actions/runs/50528280263) matched the independently assembled 267-entry source manifest SHA-256 `62a168c4c3088caf72019ce9dfd50c2f1648f97fc51e855f9b9c842bcf905e7d`. The local and cloud bundles both have SHA-256 `73d644e6ebef4825f85bb2948cf08b5edef1d7b587a8b875554a15073efcd244`.

## Package and file evidence

- [All 199 installed identities](RC16_BINARY_PROVENANCE.json) matched the manifest. Five authenticated indexes account for 184 packages. Their full APK hashes matched the corresponding signed OpenWrt target or package checksums. The remaining 15 match the SDK artifacts from the same build.
- Firmware ZIP SHA-256 `2e8747fd04a9ed05ca500cf3e038678da341f0bccecec115f97522d3a63c0fbd`. SDK ZIP SHA-256 `2a9d4686e81b1293cfe8098e242874b025ddba3e74b254641573d192ca979951`.
- The [installed file comparison](RC16_FILE_COMPARISON.json) found 1,706 matching regular files and 186 matching symlinks. No missing or skipped entries. The remaining 15 paths match the reviewed RC14 image byte-for-byte or by link target. These include the login banner and system account files, the flock alternative and 10 modem or Argon customizations.
- The source archive includes the exact build project and SDK archives, the target framework, signed release metadata, three feed recipe archives, upstream downloads, historical variants and preserved notices. The RC16 feed snapshots take precedence over older alternatives. For hostapd use release 10 from the signed feed, as recorded in the matching package manifest. For ca-certificates use 20261130. Per-package compiler inputs cannot be independently reconstructed from APK identities alone.

## Notice review

The [inventory](RC16_INVENTORY.md) records package labels. All 184 official labels matched index metadata. For the three blank SDK declarations the included upstream licenses cover 3ginfo-lite and atcommands under GPL-3.0 and modemband under MIT. Retain the original files, including the Debian copyright information in the 20261130 CA archive. Ship the separate MediaTek/Ralink notice, SDK archive and packages, project source, upstream sources, this review and checksums with the image.

The cgi-io package and upstream source pin 31cb3c89 are unchanged from the [prior review](RC14_RELEASE_DECISION.md). Preserve the recipe GPL-2.0-or-later declaration and the ISC and MIT file notices. The [upstream discussion](https://github.com/openwrt/packages/issues/31846) and [proposed clarification](https://github.com/openwrt/packages/pull/31853) still leave unmarked contributions uncertain. This review follows the prior notice-preservation decision and should be revisited on upstream clarification. It provides no legal warranty.

## Hardware limits

Settings-preserving upgrade, LTE band restoration and LAN access were observed. Factory reset testing was excluded and the 24-hour soak was waived. The later board script fix and device-specific HTTPS certificate are outside the reviewed binary. The local CA private material and device backups must stay out of release assets. Do not describe this image as a stable build or claim it includes the later board fix.
