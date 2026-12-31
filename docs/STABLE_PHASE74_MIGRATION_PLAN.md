# Phase 74 Release Infrastructure Migration Plan (Non-Weakening Blueprint)

- **Status:** Planning Blueprint Only — **No release approval records or `config/stable-inputs.json` / `config/release-clearance.json` pins were migrated in Phase 73.**
- **Current Pin State (Pre-Migration):**
  - `config/stable-inputs.json` still pins historical Phase 55 build Run `52360782599` (commit `c70b8fe9bd5ed3dc2fc62f981252c01a51c727a1`, SHA-256 `1e0416d7b5fc6488f16b6db4bbc9abae777dbb775a920eb934dcda319c339b10`, 16 SDK APKs, 3-snapshot `target`+`feed`+`archive` baseline).
  - `config/release-clearance.json` still pins historical `RC21` (`cb809ee82b070ab9209803f91dc8a95498095003`, `docs/RC21_RELEASE_DECISION.md`) and lacks `release_tag: "v1.0.0"`, `source_run_id`, and `factory_first_login` fields — ensuring `.github/workflows/release.yml` strictly rejects any premature `v1.0.0` publication.
- **Target Architecture (Phase 72+ Final Candidate, currently Run `52917964525` or final post-`cgi-io` build):**
  - **2 signed upstream snapshots (`target` + `feed`)** captured automatically inside `build-evidence` artifact (`90`-day retention) rather than the historical 3-snapshot (`target` + `feed` + `archive`) RC14-derived `baseline.tar.gz`.
  - **18 SDK-built packages** (adding `librrd1=1.0.50-r8` and `rrdtool1=1.0.50-r8` compiled from `rrdtool-1.0.50-nolucida.tar.gz` with Public Domain X.Org `font-misc-misc-1.1.3` fonts) instead of 16.
  - **Updated feeds (verified from Run `52917964525` signed `target` + `feed` snapshots):** Target `openwrt` (`be3d18fc70e57c6bda02945756935599bf4bb56b`, `r33553-be3d18fc70`); `feed/feeds.conf` `base` (`446ac3d79a80a3c0097c1e357f45537c3b095c2d`), `packages` (`f20efbcc5bb8f27b4e88028932ac852bc621a02a`), `luci` (`1d5ca2b3b30b378cb4147f9c0cb4d827e5bf7473`), `routing` (`373928afa46e63cbe273d037397b7ba52a47fb23`).
  - **No weakening of any gate:** Every cryptographic SHA-256 pin, GPG `VALIDSIG` check, 199-package review completeness assertion, negative regression test, and physical `factory_first_login` verification gate is preserved or strengthened.

---

## 1. Preconditions Before Executing Phase 74 Migration

Phase 74 must be executed in **two strict sub-stages** so release approval is never migrated prematurely:

- **Stage 74A (Infrastructure & Read-Only Evidence Migration — safe while `HOLD`):**
  Migrate `config/stable-inputs.json`, `scripts/check-stable-evidence.py`, `scripts/stable-review.py`, `.github/workflows/assemble-stable-release-source.yml`, `scripts/verify-stable-release-source.py`, and `.github/workflows/release.yml` to support the final candidate's 2-snapshot + 18-SDK schema, while keeping:
  - `docs/STABLE_SOURCE_REVIEW.json` unresolved items explicitly `reviewed: false` / `decision: "hold"` (or `"pending"`),
  - `config/stable-inputs.json` `"manifest_sha256": null`,
  - `config/release-clearance.json` NOT approved for `v1.0.0` (missing `factory_first_login.status == "verified"`).
- **Stage 74B (Final Clearance — ONLY after ALL blockers close):**
  1. `cgi-io` rights resolved via Owner-approved lawful path (and if rebuilt, final firmware Run ID + SHA-256 updated).
  2. All remaining Tier 2 / Tier 3 maintainer determinations explicitly documented and signed off by the project owner (never fabricated).
  3. Physical ZLT S12 Pro hardware flash, factory reset, first-login enforcement (`docs/STABLE_FIRST_LOGIN.md`), HTTPS, SSH, Web Terminal auth, LTE band persistence/recovery, and LuCI statistics graph verification completed on the exact final `.bin`.
  4. 24-hour stability test recorded explicitly as **`WAIVED`** (never `PASS`).
  5. Assembled final `corresponding-upstream-source.tar.gz` independently verified and pinned in `config/stable-inputs.json` (`manifest_sha256`) and `config/release-clearance.json`.

---

## 2. File-by-File Migration Specification

### 2.1 `config/stable-inputs.json`
- **Current Legacy Couplings:**
  - Pins Phase 55 Run `52360782599`, commit `c70b8fe9...`, firmware SHA `1e0416d7...`.
  - Contains `baseline_asset_id: null` and `pins["baseline.tar.gz"]` pointing to legacy Phase 55 tarball.
  - `revisions` contains only 3 repos (`openwrt`, `packages`, `luci`) at older commits (`446ac3d7`, `8d895c05`, `eb5f9cd5`).
  - `pins` uses `ca-certificates_20261130.tar.xz` and legacy `feeds.conf`/`sha256sums`/`sha256sums.asc`.
- **Target Phase 74 Schema:**
  - Update `build_run_id`, `commit`, `firmware_sha256`, `package_count` (`199`), and add explicit `"sdk_package_count": 18`.
  - Replace legacy `baseline_asset_id` / `baseline.tar.gz` with pinned `build_evidence_artifact` (`build-evidence` from the SAME `build_run_id`, verified via `EVIDENCE.sha256` pin) + pinned `tier3_evidence_run_id` / `tier3_evidence_sha256` (optional read-only provenance tie).
  - Pin exact SHA-256 of:
    - `build/build-info.json`, `build/package-manifest.txt`, `build/sdk-source.tar.gz`, `build/corresponding-source.tar.gz`,
    - `evidence/EVIDENCE.sha256`, `evidence/target/sha256sums`, `evidence/target/sha256sums.asc`, `evidence/target/feeds.buildinfo`, `evidence/feed/sha256sums`, `evidence/feed/sha256sums.asc`, `evidence/feed/feeds.conf`,
    - `evidence/build-upstream-revisions.json`.
  - Update `revisions` to all 4 verified upstream repos (`openwrt`, `packages`, `luci`, `routing`) matching `feeds.buildinfo` / `feeds.conf`.
  - Update `review_sha256` to the regenerated candidate-specific `docs/STABLE_SOURCE_REVIEW.json`.
  - Keep `"manifest_sha256": null` in Stage 74A until Stage 74B final bundle assembly & independent verification!

### 2.2 `config/release-clearance.json`
- **Current State:** Still holds RC21 (`status: "approved"`, `reviewed_commit: "cb809ee8..."`, `review_evidence: "docs/RC21_RELEASE_DECISION.md"`).
- **Stage 74A Action:** **DO NOT** set `status: "approved"` or `release_tag: "v1.0.0"` prematurely. Keep RC21 record untouched (or transition to explicit `"status": "hold"` if RC21 no longer needs draft verification; keeping RC21 fails `release.yml` on `v1.0.0` AND keeps `check-release-clearance.cjs` rejecting `75354705...`).
- **Stage 74B Action (Only when all gates pass):**
  ```json
  {
    "status": "approved",
    "release_tag": "v1.0.0",
    "reviewed_commit": "<final-40-hex-commit>",
    "source_run_id": "<verified-assemble-stable-run-id>",
    "review_evidence": "docs/STABLE_RELEASE_DECISION.md",
    "source_bundle_sha256": "<verified-bundle-sha256>",
    "stability_24h_test": "WAIVED",
    "factory_first_login": {
      "status": "verified",
      "firmware_sha256": "<final-64-hex-firmware-sha256>",
      "evidence_sha256": "<sha256-of-docs/STABLE_FIRST_LOGIN.md>"
    }
  }
  ```
- **Guardrail:** Add a check in `scripts/check-release-clearance.cjs` verifying that `stability_24h_test` is never fabricated as `"PASS"` when waived, and preserving strict commit/bundle/doc path checks.

### 2.3 `scripts/stable-review.py`
- **Current Legacy Couplings:**
  - `stage()` unpacks `baseline.tar.gz` looking for 3 folders (`target`, `feed`, `archive`) and `sources/downloads/ca-certificates_20261130.tar.xz`.
  - `verify()` validates `build/*`, `docs/STABLE_SOURCE_REVIEW.json` (199 rows, all `reviewed is True` and `decision == "approved"`, non-empty `source`/`notices` SHA-256 dicts).
- **Target Phase 74 Changes:**
  - Keep **every single** `verify()` assertion intact (strict 199-package count, exact `firmware_sha256`, `reviewed is True`, `decision == "approved"`, rejecting `unknown`/`pending`/`hold`/`noassertion`/`none`, validating every `source` and `notices` path & 64-hex SHA-256).
  - Update `stage()` to stage directly from the same build's verified `build-evidence` artifact directory (`evidence/`):
    - Verify `evidence/EVIDENCE.sha256` against `cfg["pins"]["evidence/EVIDENCE.sha256"]` and verify every file listed in `EVIDENCE.sha256`.
    - Stage **2** signed snapshots (`target/` and `feed/`) — removing the obsolete `archive/` snapshot expectation (which was only needed in Phase 55 when `luci` drifted across two `packages` feed snapshots; Phase 72 Run `52917964525` has `100%` of its 181 upstream APKs in the single `target` + single `feed` signed snapshots!).
  - Add negative unit tests confirming `stable-review.py` rejects:
    - Any single package with `decision: "hold"` or `reviewed: false`,
    - Tampered `EVIDENCE.sha256` or missing `target/sha256sums.asc` / `feed/sha256sums.asc`,
    - Mismatched `firmware_sha256` or `sdk_package_count != 18`.

### 2.4 `scripts/check-stable-evidence.py`
- **Current Legacy Couplings:**
  - Hardcodes `len(wanted) == 16` (`SDK set`) on line 101.
  - Hardcodes Phase 62–67 JSON/notice SHA-256s tied to Phase 55 firmware (`1e0416d7...`), including removed legacy fonts (`GoogleSans-Regular.woff2`, `TypoGraphica.woff2`) on lines 146–148!
  - Expects `STABLE_BINARY_PROVENANCE.json`, `STABLE_FILE_COMPARISON.json`, `STABLE_SOURCE_TRACE.csv`, `STABLE_BRANDING.json` pinned to `1e0416d7...`.
- **Target Phase 74 Changes:**
  - Regenerate candidate-specific `STABLE_BINARY_PROVENANCE.json`, `STABLE_FILE_COMPARISON.json`, `STABLE_SOURCE_TRACE.csv`, `STABLE_BRANDING.json`, and `STABLE_SOURCE_REVIEW.json` for the final candidate firmware SHA-256.
  - Update SDK set verification from `16` to `cfg["sdk_package_count"]` (`18`), explicitly verifying `librrd1=1.0.50-r8` and `rrdtool1=1.0.50-r8` are in the SDK set and NOT from upstream feeds.
  - Replace the legacy `GoogleSans-Regular.woff2` / `TypoGraphica.woff2` font assertion with **positive + negative Phase 72/73 assertions**:
    - Positive: verify Ceylon Text & Ceylon Display OFL `.woff2` hashes, 26 Lucide SVG icon hashes, Public Domain GNOME MBPI `mccmnc.dat`, and RRDTool 5/5 X.Org `font-misc-misc` bitmap arrays (`0` Lucida / `0` Skarvada symbols in `librrd.so.0.0.0`).
    - Negative: fail if `GoogleSans-Regular.woff2`, `TypoGraphica.woff2`, `argon.woff`/`ttf`/`eot`/`svg`, or `Lucida`/`B&H` markers reappear anywhere in the ROM SquashFS.
  - Preserve **all** existing security & integrity checks untouched:
    - 4 MediaTek radio firmware hashes + `licenses/MediaTek-Ralink-firmware.txt` SHA-256,
    - 199 installed APK `Q1` SHA-1 metadata identity prefixes vs signed `target` + `feed` + 18 SDK APKs,
    - Factory `/etc/shadow` unset root field, `rpcd` `$p$root`, `ttyd` `/etc/shadow` guard, 4 first-login files + 4 ROM init/login guards (`dropbear`, `rpcd`, `uhttpd`, `console`),
    - Kernel LZMA decompression, `vmlinux` SHA-256, banner check, and Tier 3 `vermagic` check!
  - Preserve the read-only disclaimer: `Evidence only. This job does not establish first-login enforcement or release approval.`

### 2.5 `.github/workflows/assemble-stable-release-source.yml` (and Assembly Script)
- **Current Legacy Couplings:**
  - Downloads `baseline.tar.gz` via `releases/assets/$baseline` (`baseline_asset_id`).
  - Downloads only `ceylonwrt-v1.0.0-tozed_zlt-s12-pro` and `sdk-packages-for-build` (does NOT download `build-evidence`).
  - Verifies 3 snapshot dirs (`target`, `feed`, `archive`).
  - Calls legacy `scripts/assemble-rc16-release-source.py --candidate STABLE` which copies historical RC14 baseline downloads and hardcoded Phase 63–67 pins.
  - Uploads `stable-release-source` with `retention-days: 30`.
- **Target Phase 74 Changes:**
  - Keep strict pre-checks: `build_run_id` succeeded via `workflow_dispatch` on `.github/workflows/build-firmware.yml` at exact `cfg.commit`; ALL 199 rows in `docs/STABLE_SOURCE_REVIEW.json` satisfy `reviewed == true and decision == "approved"`.
  - Download all **3** artifacts from `build_run_id`:
    1. `ceylonwrt-v1.0.0-tozed_zlt-s12-pro` (`SHA256SUMS` verified)
    2. `sdk-packages-for-build` (`SHA256SUMS` verified, `cmp` `sdk-source.tar.gz`)
    3. `build-evidence` (`EVIDENCE.sha256` verified — eliminates fragile external release-asset `baseline.tar.gz`!)
  - Verify GPG signatures (`VALIDSIG 92C561DE55AE6552F3C736B82B0151090606D1D9` + primary `8A8BC12F46B836C0F9CDB36F1D53D1877742E911`) on both `target` and `feed` snapshots AND verify `feeds.buildinfo` / `feeds.conf` hashes inside their respective signed `sha256sums`.
  - Introduce a dedicated clean `scripts/assemble-stable-release-source.py` (leaving `assemble-rc16-release-source.py` untouched for historical RC auditability!) that:
    - Bundles ONLY candidate-specific clean sources (`sdk-source.tar.gz` with `rrdtool-1.0.50-nolucida.tar.gz`, `corresponding-source.tar.gz`, all 4 pinned upstream Git trees, all verified upstream source downloads with **zero** legacy Lucida/font/icon/mccmnc archives, Tier 3 config/object evidence, all notices, `licenses/`, and `SOURCE-SHA256SUMS`).
  - Run `python3 scripts/verify-stable-release-source.py "$bundle"` before upload.
  - Align `retention-days: 90` to match the Phase 72 artifact retention policy.

### 2.6 `scripts/verify-stable-release-source.py`
- **Current Legacy Couplings:**
  - Hardcodes `signed-release-evidence/archive/{feeds.conf,sha256sums,sha256sums.asc}` and `downloads/ca-certificates_20261130.tar.xz`.
  - Does not check for accidental re-inclusion of banned legacy assets (`gdlucida`, `GoogleSans`, `TypoGraphica`, `argon.woff`).
- **Target Phase 74 Changes:**
  - Preserve **every** archive safety check (streamed `r|gz`, regular files only, no absolute paths, no `..`, no duplicates, strict `sources/` prefix, `SOURCE-SHA256SUMS == cfg["manifest_sha256"]`, exact 1:1 manifest match).
  - Replace the 3 legacy `archive/*` member assertions with `signed-release-evidence/target/*` + `signed-release-evidence/feed/*` + `feed-recipes/routing-feed.tar` + `tier3-evidence/tier3-summary.json` + `licenses/lucide-icons-ISC.txt` + `licenses/rrdtool-xorg-misc-fixed-public-domain.txt` + `licenses/mbpi-public-domain.txt`.
  - Add a **banned-asset guard** failing immediately if any archive member path matches legacy removed assets (`rrdtool-1.0.50.tar.gz` unpatched, `GoogleSans`, `TypoGraphica`, `argon.woff`, `argon.ttf`, `argon.eot`).

### 2.7 `.github/workflows/release.yml`
- **Current State:** Already remarkably strong! Checks:
  - `CONFIRM == "I-CONFIRM-VERIFIED-RELEASE"`,
  - `config/release-clearance.json` (`status == "approved"`, `release_tag == "v1.0.0"`, `source_run_id == SOURCE_RUN_ID`, `factory_first_login.status == "verified"`, `factory_first_login.firmware_sha256 == cfg.firmware_sha256`, `docs/STABLE_FIRST_LOGIN.md` non-empty & exact SHA-256 match),
  - `build_run_id` + `head_sha` + `check-release-clearance.cjs` + `security-audit.sh`,
  - `stable-review.py --release release-assets`,
  - SDK APK `ADBd` header check & bundling into `sdk-apks.tar.gz`,
  - `verify-stable-release-source.py` + `SOURCE-SHA256SUMS` verification,
  - Creates a **DRAFT** GitHub release only (never auto-publishes).
- **Minimal Targeted Phase 74 Enhancements (Zero Weakening):**
  1. In `Bundle verified SDK APKs from the same build`, enforce exact SDK APK count matching `config/stable-inputs.json` (`sdk_package_count`, i.e., `18`) instead of merely `((${#apks[@]} > 0))`.
  2. In `Verify reviewed source bundle`, also compare `licenses/lucide-icons-ISC.txt` and `licenses/rrdtool-xorg-misc-fixed-public-domain.txt` against the assembled source bundle (alongside `licenses/cgi-io-notices.txt` if `cgi-io` remains distributed) and verify `release-assets/SHA256SUMS` includes all notice documents.
  3. Keep `existing_draft_id` and `--draft` protection 100% unchanged.

---

## 3. Regression & Negative Test Matrix Required in Phase 74

Before merging any Phase 74 migration PR/commit:
1. **Negative Test — Pending/Hold Package:** Flip 1 row in a temp copy of `STABLE_SOURCE_REVIEW.json` to `decision: "hold"` -> `stable-review.py` MUST fail.
2. **Negative Test — Wrong SDK Count:** Drop 1 SDK APK (`17` instead of `18`) -> `check-stable-evidence.py` MUST fail.
3. **Negative Test — Banned Legacy Asset in Bundle:** Inject a dummy `sources/downloads/rrdtool-1.0.50.tar.gz` or `GoogleSans` entry -> `verify-stable-release-source.py` MUST fail.
4. **Negative Test — Missing First-Login Evidence:** Clear `factory_first_login.status` -> `release.yml` gate expression MUST fail.
5. **Negative Test — Wrong Commit / Firmware SHA:** Pass Phase 55 or Phase 70 SHA -> `check-release-clearance.cjs` and `stable-review.py` MUST fail.
6. **Positive Test — End-to-End Dry Run:** Run `check-stable-evidence.py` and `verify-stable-release-source.py` against the verified candidate artifacts and confirm clean `0` exit status.
