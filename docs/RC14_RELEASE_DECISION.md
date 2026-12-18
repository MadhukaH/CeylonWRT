# RC14 source and license release review

## Decision

Approve release of the RC14 candidate identified by build commit
9516fe0fe6742cf1c84a41c23bcca853cd695d3c and image SHA-256
d43ee372459370a52422fb460ff55d74bb480eb78252047434d53d7ff58942a8.
This is an evidence-based redistribution review for this specific candidate.
It does not certify reproducibility or provide a legal warranty.

The reviewed source bundle SHA-256 is
d3f36305c41bf40b92a9c19abe4fd42cc4edfdc2832ae661b18eef9153f516e9.
The successful [assembly run](https://github.com/MadhukaH/CeylonWRT/actions/runs/50275675057)
and independent local assembly produced the same bundle.

## Coverage and limitations

The [binary provenance review](RC14_BINARY_PROVENANCE.md) matches all 199
installed package identities to 184 signed OpenWrt package checksums and 15
SDK artifacts from the original build. The source bundle includes the original
project and SDK archives, target recipes and build framework, 63 pinned upstream
archives, recipe snapshots and 33 alternative recipe trees. The
[license inventory](RC14_LICENSE_INVENTORY.md) records the component-level
references and declared terms. The [notice review](RC14_NOTICE_REVIEW.md)
records source-header findings for archives without standalone notices.

The signed OpenWrt target manifest authenticates feeds.buildinfo with SHA-256
037f68494e8cf059f7cb49dbce7e0f73a3da4db1e73b2b8b7477ff2d2676f40b.
Its packages and LuCI revisions are 093d551675b1119a06ef224d419905e8d6b2af1a
and 75a306df84a020c57a631ef5b4c02ace56d93387. Comparing those revisions and
the signed target revision against the selected candidate recipes finds
identical source fields for 146 of 184 official package entries. The other
38 differ in release, version or source fields. The inventory uses matching
historical recipes and pinned upstream sources for these entries. Feed
buildinfo is useful corroboration and does not prove the exact inputs of each
independently built package. The signed package hashes authenticate the
distributed packages, and the source alternatives preserve relevant patches.
No claim of exact compiler-input attestation is made.

## License decisions

The package recipe for cgi-io declares GPL-2.0-or-later. The pinned upstream
main.c carries ISC terms and the multipart parser carries MIT terms.
The 2020 refactor moved ISC-noticed functions into util.c and util.h.
Subsequent changes to those functions in the same upstream project are
unmarked. The package declaration, source history and continuity of the code
support distributing the package with the GPL recipe terms and the preserved
ISC and MIT notices. The signed feed revision has the same recipe and upstream
source pin as the selected candidate. Its additional test-version.sh does not
change the compiled source. The [upstream clarification request](https://github.com/openwrt/packages/issues/31846)
remains open, so the file-level terms of unmarked contributions have not been
explicitly confirmed by their authors. Revisit this decision if upstream
provides different terms. The source bundle preserves the upstream files and
the release includes the [preserved notices](../licenses/cgi-io-notices.txt)
in the source evidence.

The firewall4 recipe declares ISC. The keyring recipe declares GPL-2.0 and its
archive contains public signing keys. The libnl-tiny recipe declares LGPL-2.1.
For mixed-license components the original source notices and license texts
remain in the corresponding archives and recipe snapshots. The bundled
MediaTek/Ralink firmware is subject to separate binary redistribution terms.
The release includes its copyright and disclaimer notice as a separate asset.
The firmware blobs are distributed unmodified. No endorsement by the vendor
is claimed.

## Security and distribution

The pinned cgi-io revision 31cb3c89 matches the patched version in
GHSA-wvhq-qmwj-grj2. The installed rpcd version 2026.10.04~d99f703e is newer
than the patched revision e37ed9d8 identified in GHSA-q5gr-86pq-vvwr.
The source and package checks do not replace runtime testing. Distribute the
firmware only for the TOZED ZLT S12 PRO and provide the source bundle,
checksums, notices and SDK packages alongside it.
