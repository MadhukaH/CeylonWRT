# RC14 release clearance review

> **Update (2026-12-18):** This checklist is kept as the original review record. The outcome is in the [release decision](RC14_RELEASE_DECISION.md), which approves this candidate, and `config/release-clearance.json` is `approved` for this exact build. The "Pending" status below describes the state when the checklist was written.

## Status

**Pending.** This review covers build
`9516fe0fe6742cf1c84a41c23bcca853cd695d3c` and image SHA-256
`d43ee372459370a52422fb460ff55d74bb480eb78252047434d53d7ff58942a8`.
The [firmware run](https://github.com/MadhukaH/CeylonWRT/actions/runs/50236049289)
and [source collection](https://github.com/MadhukaH/CeylonWRT/actions/runs/50254867234)
identify the original artifacts. No release has been authorized by this review.

## Verified evidence

| Evidence | Result |
| --- | --- |
| Installed package identities | 199 of 199 accounted for |
| Official packages | 184 APKs match SHA-256 in archived, GPG-signed OpenWrt release manifests and their metadata matches the installed identities |
| SDK packages | 15 match the original build's SDK artifact |
| Installed files | 1,706 regular files and 186 symlinks matched; 15 classified differences are described in the binary review |
| Published feed recipe trees | 171 of 184 match the candidate tree and 183 match the recipe file |
| Source archive pins | 63 upstream archives verified in the original collection |
| Recipe alternatives | 33 source snapshots for 12 differing recipes are pinned in the variant catalog |
| Wi-Fi script source | 31 of 31 installed payload files match the selected source tree byte for byte |

See the [binary review](RC14_BINARY_PROVENANCE.md), [signed comparison](RC14_SIGNED_SOURCE_COMPARISON.json),
[source inventory](RC14_LICENSE_INVENTORY.md), and [notice review](RC14_NOTICE_REVIEW.md).
The assembly script verifies both signed manifests, downloads and checks the
184 APKs, verifies their metadata identities, and checks every pinned recipe
snapshot. It also includes the original SDK and project sources, target build
recipes, upstream archives, notices and build framework snapshots.
The [Wi-Fi source comparison](RC14_WIFI_SOURCE_MATCH.json) checks the installed
script hashes against the signed APK metadata and the selected source tree.

The [assembly run](https://github.com/MadhukaH/CeylonWRT/actions/runs/50275675057)
completed successfully. Its 268 source entries passed checksum verification.
The output SHA-256 was
`d3f36305c41bf40b92a9c19abe4fd42cc4edfdc2832ae661b18eef9153f516e9`,
matching the independently assembled local bundle. The Actions artifact has
limited retention.

## cgi-io

The [package recipe](https://github.com/openwrt/packages/blob/f36e3e98df4472c65e1e53c87a92894af0ac58ce/net/cgi-io/Makefile)
declares GPL-2.0-or-later. The pinned [main.c](https://github.com/openwrt/cgi-io/blob/31cb3c89f02d918d7f17bf62a80c852fc38a1ca1/main.c)
has an ISC notice and the multipart parser identifies MIT. The
[2020 refactor](https://github.com/openwrt/cgi-io/commit/6b0615b728ede4290c15526b3ed0151d9d78da91)
moved functions from the ISC-noticed main file into util.c. Later changes
to util.c have no separate license header. The [preserved notices](../licenses/cgi-io-notices.txt)
retain the upstream attributions. The recipe's license declaration does not
establish the license of every upstream file. Obtain upstream clarification
for the unmarked files before treating this discrepancy as resolved.
The [upstream request](https://github.com/openwrt/packages/issues/31846) is
open and asks for both license clarification and the package build reference.

The pinned source canonicalizes the download path before checking the file
ACL, as described by [CVE-2026-62947](https://github.com/openwrt/openwrt/security/advisories/GHSA-jw5r-xhf5-2xcq).
The installed executable matches the signed package's file hash. The exact
source used to compile that official binary is not independently attested.

## Remaining clearance decisions

* The signed release manifests authenticate APKs and feed metadata. The
  package metadata lacks source commit attestations. Feed snapshots and
  matching versions provide candidates, including the alternative trees in
  the bundle. They cannot establish every original compiler input.
* Confirm the source and applicable notices for each distributed component,
  including mixed-license files, the unmarked cgi-io files, and packages
  without standalone license files. The original notice index preserves
  paths and hashes and is not a legal determination.
* Confirm the MediaTek/Ralink firmware redistribution conditions in the
  [included notice](../licenses/MediaTek-Ralink-firmware.txt) and ensure
  the notice accompanies every distribution.
* Obtain source/build attestation from the relevant upstream or produce a
  new fully pinned build with captured source, patches and build inputs.
  A new build requires its own inventory and clearance review.
* Run the [assembly workflow](../.github/workflows/assemble-rc14-release-source.yml)
  after the changes are available on GitHub. Review its bundle and record
  its SHA-256 and exact build commit in the clearance record only after
  resolving the items above. The source artifact is temporary, so retain
  the verified bundle and the original source-review artifact securely.

The release and GHCR workflows reject a pending record. A successful
assembly alone does not approve redistribution.
