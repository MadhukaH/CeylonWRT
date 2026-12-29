# Stable candidate decision record

Build 52360782599, commit c70b8fe9bd5ed3dc2fc62f981252c01a51c727a1.
This report is not distribution approval. The 199 records in
[the trace](STABLE_SOURCE_TRACE.csv) are joined by package name to
STABLE_SOURCE_REVIEW.json and STABLE_FILE_COMPARISON.json.

## Findings

All 183 non-SDK recipe digests matched the pinned trees. Each of the 62
download digests appeared in a pinned recipe or include, including
target/linux/generic/kernel-6.12. The 16 SDK records were located in the
SDK or project source archives. The ttyd and collectd nested downloads match
their recipe hashes. These checks establish presence and integrity, not
the license of every linked object or reproducibility of the build.
The trace identifies 167 ordinary source and notice reviews, 25 special
scope reviews, five mt76 driver records, one cgi-io decision and one
project package. None has been signed off for stable binaries.

### Radio firmware

The matching mt76 snapshot 39c960c3 supplies firmware/LICENSE, byte-identical
to [the shipped review notice](../licenses/MediaTek-Ralink-firmware.txt).
mt7603_e1.bin and mt7603_e2.bin matched by name and content. mt7662.bin
matched mt7662_firmware_e3_v2.3.bin and mt7662_rom_patch.bin matched
mt7662_patch_e3_hdr_v0.0.2_P69.bin. CI checks all four exact hashes.

The identified terms permit unmodified binary redistribution with conditions.
Include the complete notice and disclaimer in distribution materials, do
not claim endorsement, and retain the restrictions and patent terms.
This finding covers only these four files. Treat driver sources separately.
Retain the upstream BSD notice and examine the BSD-3-Clause-Clear package
label against the applicable driver files before signing off.

### cgi-io

The 31cb3c89 archive contains ISC main.c, the MIT parser and unmarked
util.c and util.h. Refer to [the history](RC21_CGI_IO_AUDIT.md) and
[the scoped review](STABLE_RIGHTS_FINDINGS.md). The package field supports
the GPL-2.0-or-later interpretation but does not resolve all contributions.
[Issue 31846](https://github.com/openwrt/packages/issues/31846) and
[PR 31853](https://github.com/openwrt/packages/pull/31853) were still open.
Retain both original notices. Obtain documented upstream clarification or
qualified review of the unresolved contributions before stable sign-off.

## Maintainer checklist

1. Confirm project authorship and permission to redistribute artwork,
   theme assets, changes and third-party scripts. Document any exclusions.
2. Review the per-package obligations and sign only supported decisions.
   Get the cgi-io determination first. Reconcile chat, musl, GCC exceptions,
   LGPL relinking, drivers, plugins and bundled components with actual inputs.
3. Confirm that the release materials include the full radio terms and the
   exact unchanged firmware. Check build, modification, installation and
   relinking instructions against the actual binary. An approval cannot
   supply missing third-party rights.
4. After the rights review, approve a reviewed baseline location and inspect
   the resulting source manifest independently. Bind any later release
   decision to the exact firmware, source digest and workflow runs.
5. Review the remaining factory boot evidence separately. Do not treat the
   isolated test adapter as a board boot. No release action is requested here.
