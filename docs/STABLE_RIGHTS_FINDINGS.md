# Stable source review decision

Hold for build 52360782599. See [199 package records](STABLE_PACKAGE_TRIAGE.md).
32 packages have specific scope questions, 53 more depend on recipe or header
indexes and 114 have mapped notice text. These groups describe evidence quality.

## cgi-io 2026.07.21~31cb3c89-r1

Archive SHA-256 is ecb2ce93b5f62d9fa35ca2b514faa5ef14e462d782bc1dd0de0e4b2ecabcec71.
The [history audit](RC21_CGI_IO_AUDIT.md) traces util.c to main.c in 6b0615b
and later changes through 31cb3c8. Retain the ISC main.c notice and MIT
parser terms in [the notice file](../licenses/cgi-io-notices.txt).
Inheritance supports the ISC provenance of copied material. It leaves
questions about new contributions and the unmarked header.

The [issue discussion](https://github.com/openwrt/packages/issues/31846)
distinguishes the packaging header from the upstream GPL-2.0-or-later
field and asks authors to confirm combined terms.
[PR 31853](https://github.com/openwrt/packages/pull/31853) remained open
at review. Neither establishes a new grant. Resolve the scope with authors
or a documented legal assessment. RC21 approval does not cover this build.

## Other findings

* chat.c carries MIT SPDX while package metadata states BSD-4-Clause.
  Inventory linked sources before selecting terms.
* musl COPYRIGHT states MIT with exceptions. Review libc, libpthread and
  librt separately from GCC runtime exception eligibility.
* Separate mt76 driver grants from Ralink binary permission. Preserve
  unmodified radio firmware and verify notice coverage for each blob.
* Inspect SDK web assets and plugin licenses individually. Retain the source
  set privately pending complete notice and corresponding source review.

## Phase 60 source selection

[Disposition](STABLE_SOURCE_DISPOSITION.csv) covers source only.
One project package has two original GPL-2.0-only files with license included.
29 packages share ten trees with 154 selected original ISC files.
Retain all copyright and permission notices. Only main.c was selected from
cgi-io. The other 169 packages are outside these limited archives.
Neither archive constitutes full corresponding source for firmware.

Tree counts repeat. The first 4096 bytes of selected code files up to
2 MB were checked for SPDX and common grant phrases. Leading markers show
up to three frequent matches and can include unrelated tests. Absence
of markers does not establish absence of permission. Join by name to
STABLE_SOURCE_REVIEW.json for evidence. All binary decisions remain pending.
