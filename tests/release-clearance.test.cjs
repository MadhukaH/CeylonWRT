// SPDX-License-Identifier: GPL-2.0-only
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const { validateClearance } = require('../scripts/check-release-clearance.cjs');
const commit = 'a'.repeat(40);

test('clearance requires an approved review of the exact build', () => {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'techdisk-clearance-'));
  try {
    fs.mkdirSync(path.join(dir, 'docs'));
    fs.writeFileSync(path.join(dir, 'docs', 'review.md'), 'Reviewed source evidence.');
    const record = { status: 'approved', reviewed_commit: commit, review_evidence: 'docs/review.md', source_bundle_sha256: 'c'.repeat(64) };
    assert.doesNotThrow(() => validateClearance(record, commit, dir));
    assert.throws(() => validateClearance({ ...record, status: 'pending' }, commit, dir));
    assert.throws(() => validateClearance({ ...record, source_bundle_sha256: '' }, commit, dir));
    assert.throws(() => validateClearance(record, 'b'.repeat(40), dir));
    assert.throws(() => validateClearance({ ...record, review_evidence: 'docs/../review.md' }, commit, dir));
    assert.throws(() => validateClearance({ ...record, review_evidence: 'docs/missing.md' }, commit, dir));
    assert.throws(() => validateClearance(record, 'invalid', dir));
  } finally {
    fs.rmSync(dir, { recursive: true, force: true });
  }
});
