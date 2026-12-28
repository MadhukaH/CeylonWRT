# Stable candidate inventory and decision

**HOLD. No authorization to distribute binaries.** Build 52276564291 used
6f4094904c4a98784951824f5e75b97e4bef0ded, OpenWrt 25.12.7
r33553-be3d18fc70, tozed_zlt-s12-pro. The sysupgrade SHA-256 is
c3d4ac286e860077c92a65dc67ff80b020a225e96d9ec7267393434e79ef4cce.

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
STABLE_FILE_COMPARISON.json covers 1,658 payload entries. Of those, 1,454
regular files and 186 links matched directly. Nine transformations replayed,
two outputs matched build pins, three matched project assets and three generated
account files matched the preceding image. The BusyBox flock link points to
util-linux-flock. The SDK archive's 459 regular files matched RC29, and 189
project files matched the build commit. This is not a reproducible build claim.

## Rights review

STABLE_SOURCE_REVIEW.json lists declared licenses and candidate evidence.
A matching hash establishes integrity only. The reviewed and decision fields
remain open for release sign-off. Indexes and recipe trees are supporting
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
