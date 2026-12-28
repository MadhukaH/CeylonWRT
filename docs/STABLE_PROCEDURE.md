# Stable source and release procedure for OpenWrt 25.12.7

The release job only creates drafts. Leave config/stable-inputs.json unset until the
exact build and redistributable evidence are available. Never upload private audit
archives. RC21 approval covers only that commit and bundle.

1. Build version 1.0.0 for tozed_zlt-s12-pro via build-firmware.yml. Keep both
   artifacts from that run. Check the firmware checksum and the 199 installed APK
   identities against the target, shared feeds, archived feed and SDK. Review any
   package count change before changing the expected count.
2. Prepare docs/STABLE_BINARY_PROVENANCE.json and docs/STABLE_FILE_COMPARISON.json
   using the project comparison schemas. Review each changed file and provide
   docs/STABLE_INVENTORY.md. Include the source and changes to the account files,
   board defaults, NCM, 3ginfo, Argon, modem menu, ttyd and flock provider where
   applicable. Resolve unmarked files, applicable runtime exceptions and firmware
   notice terms with the maintainer before recording a rights decision.
3. Create docs/STABLE_SOURCE_REVIEW.json as an array of unique package records.
   Each contains name, version, license, firmware_sha256, reviewed (boolean),
   decision (approved only after review), source and notices. Both latter fields
   are nonempty maps from bundle paths relative to sources/ to SHA-256 strings.
   Include actual notices and matching sources. A package declaration alone is
   insufficient. Include modified files and their build instructions.
4. Make a reviewed gzip tar baseline with regular files under sources/ and no
   directory entries. Include downloads/ (including ca-certificates_20261130.tar.xz),
   notices/, recipes/, target-build-recipes.tar, upstream-notice-index.json,
   MediaTek-Ralink-firmware.txt and signed-release-evidence/ containing
   framework/openwrt.tar, variants/, variant-catalog.json, cgi-io-notices.txt
   and openwrt-release-key.asc. Under signed-release-evidence/ include target/,
   feed/ and archive/, each with sha256sums and sha256sums.asc and the exact
   signed feeds.buildinfo (target) or feeds.conf (package snapshots). Preserve
   any differing archived recipe trees under variants/. Review the target
   version and revision against build info. Only after rights review, use a
   separate restricted draft asset in this repository for the baseline.
5. Set baseline_asset_id, build_run_id, commit, package_count, firmware_sha256,
   review_sha256, revisions (openwrt from base, packages, luci) and the exact
   PINS keys from scripts/assemble-rc16-release-source.py with newly computed
   hashes. Run scripts/stable-review.py WORK, verify all three signatures and
   signed metadata hashes as in the workflow, and assemble locally with
   python3 scripts/assemble-rc16-release-source.py --candidate STABLE WORK OUT.
   WORK contains baseline.tar.gz, build/ and sdk/. Independently inspect the
   resulting files and record the hash of SOURCE-SHA256SUMS as manifest_sha256.
   Do not accept a changed manifest based solely on the job output.
6. Run assemble-stable-release-source.yml, compare the verified bundle, and
   obtain a separate maintainer decision for the exact commit and bundle.
   The clearance record needs status, release_tag, source_run_id, reviewed_commit,
   review_evidence and source_bundle_sha256. Run the existing release workflow
   with the matching artifact and both run IDs. Review the draft before publication.

The RC29 24-hour observation was waived by the maintainer. This provides no
24-hour pass or first-boot evidence for the stable image.

## Evidence inspection before clearance

Run inspect-stable-candidate.yml to compare the original build and SDK with
the review records. This workflow is read-only and cannot approve a release.
The stable draft gate requires a factory_first_login object in the clearance
record with status verified, firmware_sha256 for the tested image and
evidence_sha256 for the completed docs/STABLE_FIRST_LOGIN.md report.
Do not sign the current hold report. Changing firmware invalidates the pins.
