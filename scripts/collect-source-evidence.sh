#!/usr/bin/env bash
# SPDX-License-Identifier: GPL-2.0-only
# Collect pinned source candidates for the RC14 image. Review is still required.
set -euo pipefail
: "${REVIEW_ROOT:?Set REVIEW_ROOT to a new temporary directory}"
: "${ARTIFACT_DIR:?Set ARTIFACT_DIR to the verified firmware artifact directory}"
: "${PROJECT_ROOT:?Set PROJECT_ROOT to the control repository checkout}"
[[ ! -e "$REVIEW_ROOT" ]] || { echo 'Review directory already exists'; exit 1; }
jq -e '.git_commit == "9516fe0fe6742cf1c84a41c23bcca853cd695d3c" and .version == "1.0.0-rc14"' "$ARTIFACT_DIR/build-info.json" >/dev/null
mkdir -p "$REVIEW_ROOT/sources"
out="$REVIEW_ROOT/sources"
node "$PROJECT_ROOT/scripts/collect-pinned-sources.cjs" "$PROJECT_ROOT/config/rc14-source-map.json" "$REVIEW_ROOT/git" "$out"
python3 "$PROJECT_ROOT/scripts/index-source-notices.py" "$out/downloads" "$out/upstream-notice-index.json"
cp "$ARTIFACT_DIR"/{build-info.json,package-manifest.txt,sdk-source.tar.gz,corresponding-source.tar.gz} "$out/"
cp "$PROJECT_ROOT/docs/RC14_LICENSE_INVENTORY.md" "$out/"
cp "$PROJECT_ROOT/licenses/MediaTek-Ralink-firmware.txt" "$out/"
printf '%s  %s\n' '77c0eb6b7915fdb17b328c1eff3d2074bff2025e88603ac59e01ffc07ba0b541' \
  "$out/MediaTek-Ralink-firmware.txt" | sha256sum -c -
cat > "$out/REVIEW-STATUS.txt" <<'EOF'
Candidate evidence only. Recipe matches and upstream hashes do not prove
the provenance of the firmware's downloaded binary packages.
Review the source snapshots, project and SDK patches, copyright notices,
firmware redistribution terms, and packages without separate archive pins.
EOF
(cd "$out" && find . -type f -print0 | sort -z | xargs -0 sha256sum > "$REVIEW_ROOT/SOURCE-SHA256SUMS")
mv "$REVIEW_ROOT/SOURCE-SHA256SUMS" "$out/"
tar -C "$REVIEW_ROOT" -czf "$REVIEW_ROOT/source-review-candidate.tar.gz" sources
echo "Candidate source bundle: $REVIEW_ROOT/source-review-candidate.tar.gz"
