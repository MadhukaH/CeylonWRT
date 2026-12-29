# Stable candidate inventory and decision

**HOLD. No authorization to distribute binaries.** Build 52360782599 used
c70b8fe9bd5ed3dc2fc62f981252c01a51c727a1, OpenWrt 25.12.7
r33553-be3d18fc70, tozed_zlt-s12-pro. The sysupgrade SHA-256 is
1e0416d7b5fc6488f16b6db4bbc9abae777dbb775a920eb934dcda319c339b10.

## Evidence

The 199 installed name and version pairs matched the APK database. Target 77,
current shared feed 106 and same-run SDK 16. No archived APK was needed.
The additional signed snapshot supports historical comparisons. Verify the
target and both feed signatures against the repository release key. The
baseline pins signed config.buildinfo, version.buildinfo and feeds.buildinfo,
four recipe trees, 62 downloads, upstream notices and notice candidates.
The separate SDK and project archives from this run are also required.
The local baseline is private pending review. Do not attach it to a public release.

STABLE_BINARY_PROVENANCE.json records full APK hashes and metadata hashes.
STABLE_FILE_COMPARISON.json covers 1,658 payload entries. Of those, 1,450
regular files and 186 links matched directly. Thirteen transformations replayed,
two outputs matched build pins, three matched project assets and three generated
account files matched the preceding image. The BusyBox flock link points to
util-linux-flock. The SDK archive's 459 regular files matched RC29, and 202
project files matched the build commit. This is not a reproducible build claim.

## Rights review

STABLE_SOURCE_REVIEW.json lists declared licenses and candidate evidence.
A matching hash establishes integrity only. Phase 62 recorded 23 build-specific package decisions. Phase 63 recorded 59 more. Phase 64 added 33. Phase 65 added 23. Phase 66 added 17. Phase 67 added 15. See STABLE_PHASE67.md for the remaining 29. Indexes and recipe trees are supporting
evidence. Where a package lacks a standalone grant, inspect individual files
before relying on a declaration. Retain attribution and notices for modified
files, including Argon assets, NCM, ttyd and modem applications. Check SDK
archives and patch distribution requirements against the exact artifacts.

- cgi-io 2026.07.21~31cb3c89-r1 matches the RC21 audit APK, mirror hash
  ecb2ce93b5f62d9fa35ca2b514faa5ef14e462d782bc1dd0de0e4b2ecabcec71
  and pinned notice file. See RC21_CGI_IO_AUDIT.md for authorship. The
  GPL-2.0-or-later recipe and ISC/MIT notices do not alone settle unmarked
  util.c and util.h. See https://github.com/openwrt/packages/issues/31846
  and https://github.com/openwrt/packages/pull/31853. No approval transfers.
- For libc, libpthread and librt review musl COPYRIGHT separately from the
  inherited GCC package field. Preserve GCC COPYING3 and COPYING.RUNTIME
  and check exception eligibility for libgcc1 and libatomic1.
- Review the chat package's BSD-4-Clause declaration alongside the permissive
  chat.c header. Retain firmware-specific MediaTek terms. Four radio blobs
  matched the source snapshot. Verify all applicable terms before release.

The stable source assembly, independent manifest review and final approval
remain pending. No draft, public release or package registry upload is authorized
by this inventory. See STABLE_FIRST_LOGIN.md and STABLE_PROCEDURE.md.

## Updated candidate review

The SDK source archive changed digest but its 459 regular file contents
match the earlier stable candidate. The luci-app-atcommands APK changed
digest and metadata identity. Its installed regular file contents matched.
The four service and console guards replayed from the previous ROM against
the upstream SHA-256 pins. Setup assets are additional project files.
The isolated CGI tests use mock account storage and service controls.
They do not prove a first boot on clean hardware.

A settings-preserving upgrade retained 22 configuration and credential
file hashes. Field testing used a YouTube-only mobile plan. YouTube HTTPS
worked while general HTTPS, ICMP and time sync remained unverified or
failed. The plan is a possible cause. No unrestricted SIM comparison was
available. The 24-hour soak was waived, not measured as a pass.
