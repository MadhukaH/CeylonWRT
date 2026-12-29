# Phase 63 | Stable candidate package review

Build 52360782599 only. The [ledger](STABLE_PHASE63.json) covers all 176
previously open entries. The first pass checked declarations, referenced
source and notice digests, installed paths and ROM change records. Pending
entries have not all had exhaustive object-level review. The [queue](STABLE_OPEN_ITEMS.csv)
lists 117 holds. Together with Phase 62, 82 of 199 have conditional engineering
decisions for installed payloads. These do not authorize publishing the
firmware, standalone APKs or the source archive.

## File-level findings

- ucode-mod-rtnl and ucode-mod-nl80211 compile Apache-2.0 units despite
  the ISC package field. Carry both sets of terms, UAPI exceptions and
  modification records. No upstream NOTICE found in the examined archive.
- liblucihttp0 and liblucihttp-ucode carry ISC file grants alongside the
  project MIT license. Preserve both. Retain the original APK metadata.
- For the five mt76 drivers the ledger lists Kbuild inputs. Keep Clear BSD
  file terms and upstream BSD text. Dual BSD/GPL tags corroborate the
  source review. The Airoha offload path is outside this ramips build.
  Preserve the separate Ralink terms for the four unmodified firmware
  payloads. No grant for modified blobs is inferred.
- Seven ISC library or plugin payloads have direct file grants.
- 34 Linux packages have GPL-compatible module tags and GPLv2 SPDX
  identifiers on mapped C units. Nine others install autoload tokens
  with boot links where present. Neither result clears the kernel itself.

## Conditions and limits

Keep [additional notices](STABLE_PHASE63_NOTICES.txt), Phase 62 notices,
original source headers, target patches, configuration and build scripts.
Kbuild mappings include possible optional objects and do not constitute
a reproducible build. Hash checks cover regular files, excluding links.
The Apache and kernel texts apply within their respective scopes.
Complete the combined work and corresponding source review before release.
The cgi-io utility grant remains open for this build. No RC21 decision
was transferred. The release gate must reject this partial review.
