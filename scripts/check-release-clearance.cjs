// SPDX-License-Identifier: GPL-2.0-only
// A maintainer must review the exact build and record evidence before release.
const fs = require('fs');
const path = require('path');
const root = path.resolve(__dirname, '..');

function fileSha256(filename) {
  const hash = require('node:crypto').createHash('sha256');
  const fd = fs.openSync(filename, 'r');
  const buffer = Buffer.allocUnsafe(1024 * 1024);
  try {
    let count;
    while ((count = fs.readSync(fd, buffer, 0, buffer.length, null)) > 0)
      hash.update(buffer.subarray(0, count));
    return hash.digest('hex');
  } finally {
    fs.closeSync(fd);
  }
}

function validateClearance(record, commit, rootDir) {
  if (!/^[a-f0-9]{40}$/.test(commit || '')) throw Error('Invalid build commit');
  if (!record || record.status !== 'approved') throw Error('License clearance is pending');
  if (record.reviewed_commit !== commit) throw Error('Clearance does not match build commit');
  if (!/^[a-f0-9]{64}$/.test(record.source_bundle_sha256 || ''))
    throw Error('Reviewed source bundle SHA-256 is required');
  if (record.release_tag === 'v1.0.0') {
    if (record.stability_24h_test === 'PASS')
      throw Error('24-hour stability test was waived and must never be recorded as PASS');
    if (!record.factory_first_login || record.factory_first_login.status !== 'verified' ||
        !/^[a-f0-9]{64}$/.test(record.factory_first_login.firmware_sha256 || '') ||
        !/^[a-f0-9]{64}$/.test(record.factory_first_login.evidence_sha256 || '')) {
      throw Error('Physical factory first-login verification is required for v1.0.0');
    }
  }
  const evidence = record.review_evidence;
  if (typeof evidence !== 'string' || !/^docs\/[A-Za-z0-9_./-]+\.md$/.test(evidence) ||
      evidence.split('/').some(part => part === '..' || part === '.')) {
    throw Error('A repository review document under docs/ is required');
  }
  const evidencePath = path.join(rootDir, evidence);
  if (!fs.statSync(evidencePath, { throwIfNoEntry: false })?.isFile() ||
      !fs.readFileSync(evidencePath, 'utf8').trim()) throw Error('Review document is missing or empty');
}

if (require.main === module) {
  try {
    const record = JSON.parse(fs.readFileSync(path.join(root, 'config/release-clearance.json'), 'utf8'));
    validateClearance(record, process.argv[2], root);
    if (process.argv[3]) {
      const digest = fileSha256(process.argv[3]);
      if (digest !== record.source_bundle_sha256) throw Error('Source bundle does not match reviewed SHA-256');
    }
    console.log('Release clearance matches the build commit.');
  } catch (error) {
    console.error(error.message);
    process.exitCode = 1;
  }
}
module.exports = { validateClearance, fileSha256 };
