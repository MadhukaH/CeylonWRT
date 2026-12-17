# Build Manifests

Release manifests (`package-manifest.txt`, `SHA256SUMS`, `build-info.json`) are generated automatically during verified firmware builds by `scripts/generate-manifest.sh` and attached to GitHub Actions artifacts and controlled GitHub Releases.

The declarative package selection source of truth lives in `config/packages.txt` and pinned third-party versions live in `config/third-party.lock`.
