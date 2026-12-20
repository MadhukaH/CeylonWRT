# RC17 source and redistribution review

## Decision

Approve RC17 for pre-release source and package clearance under the same notice-preservation conditions as RC14. Publication remains a separate manual action.

## Scope

This engineering decision covers only the Home LTE Edition test candidate for TOZED ZLT S12 PRO from [build 50528783095](https://github.com/MadhukaH/CeylonWRT/actions/runs/50528783095), commit `d0e8081645f52031f3fdbb33438044dd24417b32`. The sysupgrade image SHA-256 is `2876ede819b00e08c6abb7d6c2ddb978a15872e5da28f91923c0803c915b844e`.

The [source run](https://github.com/MadhukaH/CeylonWRT/actions/runs/50583119986) matched the independently assembled 267-entry source manifest SHA-256 `8f5e853343996e9cf5c64aa664f5317878ee3327d59f4c560b72d10e2977dca0`. The local and cloud bundles both have SHA-256 `d7baa71c3be497be64e96089dff129f3c1ec4962713e6c92dc5a7cd1e6bb6959`.

## Package and file evidence

- [All 199 installed identities](RC17_BINARY_PROVENANCE.json) matched the manifest. Five authenticated indexes account for 184 packages. Their full APK hashes matched the corresponding signed OpenWrt target or package checksums. The remaining 15 match the SDK artifacts from the same build.
- Firmware ZIP SHA-256 `8d6930651d69d85d8c61f639fcdc62c9b167e7d545d6a613636c838d1f4fcdcd`. SDK ZIP SHA-256 `f36a165697cb3b9c8023bae21a3f3d935169193fad756e59f6672150aeab09ed`.
- The [installed file comparison](RC17_FILE_COMPARISON.json) found 1,706 matching regular files and 186 matching symlinks. No missing or skipped entries. The remaining 15 paths match the reviewed RC14 image byte-for-byte or by link target. These include the login banner and system account files, the flock alternative and 10 modem or Argon customizations.
- The source archive includes the exact build project and SDK archives, the target framework, signed release metadata, three feed recipe archives, upstream downloads, historical variants and preserved notices. The RC17 feed snapshots take precedence over older alternatives. For hostapd use release 10 from the signed feed, as recorded in the matching package manifest. For ca-certificates use 20261130. Per-package compiler inputs cannot be independently reconstructed from APK identities alone.

## Notice review

The [inventory](RC17_INVENTORY.md) records package labels. All 184 official labels matched index metadata. For the three blank SDK declarations the included upstream licenses cover 3ginfo-lite and atcommands under GPL-3.0 and modemband under MIT. Retain the original files, including the Debian copyright information in the 20261130 CA archive. Ship the separate MediaTek/Ralink notice, SDK archive and packages, project source, upstream sources, this review and checksums with the image.

The cgi-io package and upstream source pin 31cb3c89 are unchanged from the [prior review](RC14_RELEASE_DECISION.md). Preserve the recipe GPL-2.0-or-later declaration and the ISC and MIT file notices. The [upstream discussion](https://github.com/openwrt/packages/issues/31846) and [proposed clarification](https://github.com/openwrt/packages/pull/31853) still leave unmarked contributions uncertain. This review follows the prior notice-preservation decision and should be revisited on upstream clarification. It provides no legal warranty.

## RC17 upgrade observations and limits

The names and versions of all 199 packages match RC16. Only luci-app-atcommands changed APK identity. Its nine file hashes and all 453 SDK source files matched RC16.

A settings-preserving upgrade retained the LTE selection, Wi-Fi and device HTTPS certificate. On first boot the stock board setup appended a duplicate wwan entry before the RC17 defaults guard ran. The test unit was corrected against its backup. All 22 tracked settings files then matched. This is a known limitation of the release candidate.

The [subsequent build fix](https://github.com/MadhukaH/CeylonWRT/commit/f0e69a9) removes the append before the board script enters SquashFS. It applies to future builds only and needs a separate hardware upgrade test. No factory reset was performed. The extended soak was waived. This decision covers the RC17 pre-release only. Keep device-specific keys, certificates and backups out of release assets.
