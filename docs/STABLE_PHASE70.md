# Phase 70 | Build evidence and license review

Distribution remains **HOLD**. This review covers the [Phase 68 candidate](https://github.com/MadhukaH/CeylonWRT/actions/runs/52697499384)
and does not approve a later rebuild. See the [25 package records](STABLE_PHASE70.json)
and [notice supplement](STABLE_PHASE70_NOTICES.txt). Three source-scope
findings are conditional. The other 22 remain open, including cgi-io.
No previous conditional decision is a maintainer signature.

## Evidence for new builds

Build Firmware snapshots target and architecture SHA-256 indexes and
detached signatures before ImageBuilder runs. It verifies the expected
OpenWrt primary and signing fingerprints, target build metadata and
feeds.conf. After validation it checks the signed upstream APK digests,
local SDK artifacts and the installed APK metadata identities from the image.
A missing or ambiguous signed file, feed drift producing a mismatched package,
or unexpected manifest fails the job. The SDK packages are locally built.
They are not signed by OpenWrt.

The separate build-evidence-RUN-ATTEMPT Actions artifact requests 90 days
of retention, subject to GitHub limits. Download it before expiry. It
contains APKs, the signed lists, project and SDK sources, source snapshots
of the target, base, LuCI and packages trees, and a checksum inventory.
Run sha256sum -c EVIDENCE.sha256 inside the extracted directory. Independently
check its GitHub artifact digest and signatures. The .tar.gz snapshots
are fetched by revision. Their local hashes are not OpenWrt signatures.
The signed-index.json file is derived from the retained original lists.
The artifact is review evidence, not all corresponding upstream downloads,
a redistribution grant, or a GitHub Release. A newer run cannot replace
the missing 19 exact APKs for the prior image.

## Source findings

* base-files. The banner matches the project file. Replaying the console
  guard reproduces login.sh. The board script removes exactly one wwan
  append. The four service accounts and network group update reproduce
  the three ROM account files from stock templates and .rusers declarations.
  Keep all six transformations with upstream and project source.
* luci-mod-dashboard. Eight installed SVG files match the upstream source
  bytes. The ledger records the latest signed-off changes and Git blob IDs.
  Retain Apache terms, creator credits and history.
* luci-lib-uqr. The installed body matches the modified LuCI copy after
  whitespace removal. The MIT reference from [uqr 0.1.3](https://registry.npmjs.org/uqr/-/uqr-0.1.3.tgz)
  carries both credits, including [Project Nayuki](https://www.nayuki.io/page/qr-code-generator-library).
  Keep the credit supplement outside the minified script. The reference
  is not proof of the exact pre-minification release.

## Additional evidence and limits

The target index pins kmod-ikconfig for 6.12.122 and ABI
056a353a2942e6b1168b526f60e3c1e1. The recovered configuration
reports MT7621, GCC 14.3.0, r33553-be3d18fc70 and CONFIG_IKCONFIG=m.
Use scripts/recover-phase70-config.py with the signed target sha256sums,
the exact module APK and an output file. The module was never installed.
[OpenWrt computes vermagic](https://github.com/openwrt/openwrt/blob/be3d18fc70e57c6bda02945756935599bf4bb56b/include/kernel-defaults.mk)
from .config.set. Applying that calculation to the recovered final config
gives a different value. Retain this distinction. The 207 backports patch
candidates are not an applied patch list. BusyBox applet links do not
determine all compile flags.

The ttyd embedded gzip matches the src/html.h byte array. The private
supplement includes 16 registry runtime candidates checked against npm
SHA-512 integrity values and their notices. The Yarn zmodem patch is in
the SDK source. This is not an independent rebuild of the browser payload.

The Argon icon README traces 28 outlines to a former font file. Its
redistribution terms are separate from the replacement text fonts.
The Lucida bitmap candidates require a separate rights determination.
Do not infer permission from an unrelated X font package.

The [cgi-io tree](https://github.com/openwrt/cgi-io/tree/31cb3c89)
still supplies no separate util.c or util.h grant. The recipe history,
[discussion](https://github.com/openwrt/packages/issues/31846) and
[unmerged PR](https://github.com/openwrt/packages/pull/31853)
do not establish a new stable-specific determination. Preserve ISC,
MIT and package notices. Resolve the ledger actions before repinning or
requesting final release approval.

## Test build result

The first [test run](https://github.com/MadhukaH/CeylonWRT/actions/runs/52905885553)
failed the SDK count gate. The resolver selected feed collectd 5.13.4-r1
and eight plugins over the reviewed SDK set. The fix binds all sixteen
package versions at the ImageBuilder formatting step. The original evidence
check remains in force.

[Run 52909778004](https://github.com/MadhukaH/CeylonWRT/actions/runs/52909778004)
at a542d491e85ed43bff30971075c50081d4ec9b81 passed. Its
[readback ledger](STABLE_PHASE70_BUILD.json) is separate from the earlier
license review. All 199 identities matched after artifact download, including
183 signed-list entries and 16 SDK APKs. All 220 evidence entries passed.
The GitHub evidence ZIP SHA-256 was
0948e2fe4cd78f9224955c71cf9f76e288a6678e1e32ea8452e777223fd4607d.
The four source archives reproduced their upstream Git tree IDs.
Within the 25 reviewed packages, five previously tracked luci-base paths
changed. The [LuCI change set](https://github.com/openwrt/luci/compare/231d1eb63b1550cec50a4fcf8ae7684447804d93...1d5ca2b3b30b378cb4147f9c0cb4d827e5bf7473)
includes dispatcher, form and UI changes. Review this exact image before
any hardware or distribution decision. The stable gate still rejects
the unpinned commit.
