# Source code availability

CeylonWRT includes project code and separately licensed upstream components.
The controlled build produces `corresponding-source.tar.gz`,
`sdk-source.tar.gz`, the image package manifest and build metadata.
These files alone do not establish complete corresponding-source coverage.

## RC14 evidence

The [release review](docs/RC14_RELEASE_REVIEW.md) records the evidence and
remaining decisions for the exact RC14 build. The [inventory](docs/RC14_LICENSE_INVENTORY.md)
covers all 199 installed packages. The [binary review](docs/RC14_BINARY_PROVENANCE.md)
and [signed comparison](docs/RC14_SIGNED_SOURCE_COMPARISON.json) link official
package identities to signed release metadata. Exact source inputs for every
official binary remain unproven.

The manual [assembly workflow](.github/workflows/assemble-rc14-release-source.yml)
creates a review bundle containing the original source collection, pinned
recipe alternatives, signed metadata, verified APK identities and build
framework snapshots. It uses the original [source collection run](https://github.com/MadhukaH/CeylonWRT/actions/runs/50254867234),
which has a limited artifact retention period. Retain the verified source
bundle and original artifact securely before expiry.

The release workflow requires an approved review for the exact firmware
commit and the exact source bundle SHA-256 in
`config/release-clearance.json`. For RC14 the record is `approved` on the
evidence in [docs/RC14_RELEASE_DECISION.md](docs/RC14_RELEASE_DECISION.md); that
review is evidence-based, gives no legal warranty and does not attest
reproducibility or exact compiler inputs. The record is bound to the RC14 build
commit and bundle, so any later build is rejected until its own source, notices
and redistribution terms have been reviewed and the record is updated. The
upstream `cgi-io` file-licence question
([openwrt/packages#31846](https://github.com/openwrt/packages/issues/31846))
had no maintainer answer at the last check (2026-12-18).

## Source requests

For a source request, open an issue in the
[CeylonWRT repository](https://github.com/MadhukaH/CeylonWRT/issues) with the
release tag and build commit. A request channel does not replace the source
delivery obligations of the applicable licenses.
