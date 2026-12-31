# Phase 69 | Stable distribution evidence

**HOLD** for [candidate 52697499384](https://github.com/MadhukaH/CeylonWRT/actions/runs/52697499384).
See the [29-package ledger](STABLE_PHASE69.json) and [notice supplement](STABLE_PHASE69_NOTICES.txt).
The 29 include cgi-io. Four source-scope findings are conditional and 25
remain open. These are engineering findings. They grant no approval for
the image, standalone packages or a different build. The previous 170
conditional decisions concern a different build.

## Candidate identity

Compared the installed APK database from the checksum-verified image with
available local APK metadata hashes using the installed Q1 prefix. Matches
covered 164 cached upstream APKs and 16 candidate SDK APKs. Metadata matches
alone cannot authenticate a feed. The 17 versioned LuCI APKs and both
rpcd modules still need exact matching APKs and signed feed evidence.
The current feed observed during review used 1d5ca2b. Both downloaded rpcd
files matched the current checksum list but failed the installed metadata
comparison. Do not substitute them.

The [upstream Git commit](https://github.com/openwrt/luci/commit/231d1eb63b1550cec50a4fcf8ae7684447804d93)
tree matches all 5,315 entries including executable flags and symlink targets.
Only two files differ from the historical archive. Both belong to the absent
attendedsysupgrade app. Run with Python 3.11+ from the repository using the
two extracted private dossier paths.

    python scripts/verify-phase69-luci.py inputs/signed-release-evidence/variants/luci.tar inputs/downloads/luci68.tar.gz

## Scope decisions

* ca-bundle. All 118 unique DERs match the server-auth selection with its
  blacklist. Debian packaging explicitly separates Mozilla data under MPL 2.0
  from GPL-2.0-or-later generator code. Keep both source sets, notices and
  corresponding source access instructions.
* fstools. CMake separates blockd from the installed programs. The ledger
  identifies twelve library C units and two executable units. Retain the
  mixed GPL and LGPL terms, sources, headers, changes and relinking provisions.
* libudebug. The upstream debian/copyright Files wildcard supplies an ISC
  statement for lib.c and lib-pcap.c, the two shared-library inputs. Include
  that notice and retain the OpenWrt package declaration and build inputs.
* odhcp6c. Four config and ubus files share one SoftAtHome notice. The ELF
  needs libubus. Preserve the complete notice and GPLv2 obligations.
  [OSI describes BSD-2-Clause-Patent as designed for GPLv2 compatibility](https://opensource.org/license/bsd-2-clause-patent).

## Remaining evidence

Eight Lucida and five misc-fixed arrays matched exactly in librrd.so.0.0.0.
Offsets and hashes are recorded. Both command-line tools depend on librrd.so.0.
Resolve font permissions before distribution. Argon font changes do not
affect this library. Preserve daemon MIT terms separately from collectd
plugin terms including the SDK iwinfo GPLv2-only patch.

The [cgi-io discussion](https://github.com/openwrt/packages/issues/31846)
distinguishes the recipe header from its upstream package declaration.
The [PR](https://github.com/openwrt/packages/pull/31853) is open. Neither
supplies a new grant for util.c or util.h. The unchanged executable and
static cgi-lib linkage retain the prior concern. Obtain upstream clarification
or a documented rights determination for this exact stable candidate.

Resolve all listed actions, generated kernel and backports configurations,
current APK provenance and corresponding source coverage before updating
stable evidence pins. Run the full verifier and obtain maintainer review.
The existing verifier rejects this candidate at Commit. No bypass was used.
