# Package distribution and source review

GitHub Packages does not provide a native OpenWrt APK repository. CeylonWRT uses GitHub Releases for downloadable SDK APK bundles and GitHub Container Registry (GHCR) for a versioned OCI archive of the same files. The OCI image is a file container and is not intended to run.

The controlled release workflow includes `sdk-apks.tar.gz` with a per-file `SHA256SUMS`. The GHCR publication workflow accepts a published release tag, verifies release checksums and checks the release clearance against the exact firmware commit. It places APKs in `/ceylonwrt/packages/` and the available source archives in `/ceylonwrt/sources/`. The owner may need to change the GHCR package visibility in GitHub settings after the first publication.

These APKs are SDK outputs. The bundle is not a signed OpenWrt package feed and cannot be added as an APK repository URL. Prefer the firmware image or a separately configured, trusted signed OpenWrt feed for installation. Verify checksums and device compatibility before using any package.

## RC14 source evidence

The source bundle also includes an index of upstream notice paths and hashes.
The index helps locate notices and does not determine license compliance.

The [RC14 inventory](RC14_LICENSE_INVENTORY.md) lists the 199 image packages and their available license and source references. It does not establish corresponding-source compliance. The manual **Collect RC14 source review evidence** workflow downloads the verified RC14 build artifact and collects pinned recipe snapshots and SHA-256-verified upstream archives from the [source map](../config/rc14-source-map.json). SDK and project sources come from the build artifact. The resulting Actions artifact is for review and expires after seven days.

Review the recipe comparison, exact source hashes, build provenance, patches, copyright notices and license obligations for each component. Some packages have only recipe or SDK source references and require individual review. Version matches alone cannot establish binary provenance. Resolve missing or mismatched sources and supply all required corresponding source and notices before publishing. Record the completed review for the exact build commit and reviewed bundle SHA-256 in `config/release-clearance.json` and its referenced document. The release gate remains pending until that review is complete.

The candidate workflow is pinned to RC14. Future builds need their own pinned revisions and review. A successful collection run does not approve a release.

## RC14 release source assembly

The [assembly workflow](../.github/workflows/assemble-rc14-release-source.yml)
uses the pinned original source-review artifact, verifies signed OpenWrt
metadata and APK identities, and adds the selected recipe snapshots and build
framework sources. It produces `rc14-release-source` with a checksum manifest.
The [release review](RC14_RELEASE_REVIEW.md) describes the remaining decisions.
The controlled release accepts this assembly artifact only after an approved
record matches the firmware commit and the bundle SHA-256.

The original source-review artifact and the assembled workflow artifact have
limited retention. Keep verified copies for long-term source delivery.
