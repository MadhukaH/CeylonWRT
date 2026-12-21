# RC21 final candidate review

**Hardware testing pending.** Keep publication blocked until hardware and license review are complete. This candidate does not supersede an approved release.

[Build 50732352301](https://github.com/MadhukaH/CeylonWRT/actions/runs/50732352301) used commit cb809ee82b070ab9209803f91dc8a95498095003 for the TOZED ZLT S12 PRO. The sysupgrade image SHA-256 is 03dd8fac0ec0d7af4cd3c9d64509ccf5a2aef9fb0895dc53b2a3803b0e2080a7.

[Source run 50735947105](https://github.com/MadhukaH/CeylonWRT/actions/runs/50735947105) verified 267 entries. The independent local assembly matched the cloud manifest a2a687f5a4906f116f3fd15a3ff92989a8869b75d48f465504ff8bc33e0b54fb and bundle 434b48632809aff9580dbfdff9c33904a39d068adb585a9b487824954a9a6eb1 (SHA-256).

- [Package provenance](RC21_BINARY_PROVENANCE.json) covers 184 signed-index and 15 same-build SDK packages. The [comparison](RC21_FILE_COMPARISON.json) retains the RC20 exception list. Unchanged authenticated package identities reused previously checked file metadata. LuCI moved to 5e806288 and the band manager is 1.0.0-r2.
- Preserve [license notices](RC21_INVENTORY.md). The [cgi-io question](https://github.com/openwrt/packages/issues/31846) and [proposed clarification](https://github.com/openwrt/packages/pull/31853) remain open. This technical review grants no legal clearance.
- Mock tests verified a delayed mask without repeating a radio cycle. Command errors remain explicit. Test physical cold boots, early UI reads, LTE_4 recovery, HTTPS and settings preservation before promotion.
- The manual draft workflow accepts v1.0.0-rc21 with build 50732352301, artifact ceylonwrt-v1.0.0-rc21-tozed_zlt-s12-pro and matching source run 50735947105. It requires separate approval for the exact commit and bundle. Artifacts must still be available at dispatch. No draft or public release was created.
