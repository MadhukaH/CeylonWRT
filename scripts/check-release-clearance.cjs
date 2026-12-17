// SPDX-License-Identifier: GPL-2.0-only
// A maintainer must review the exact build and record evidence before release.
const fs = require('fs');
const path = require('path');
const root = path.resolve(__dirname, '..');

function validateClearance(record, commit, rootDir) {
  if (!/^[a-f0-9]{40}$/.test(commit || '')) throw Error('Invalid build commit');
  if (!record || record.status !== 'approved') throw Error('License clearance is pending');
  if (record.reviewed_commit !== commit) throw Error('Clearance does not match build commit');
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
    console.log('Release clearance matches the build commit.');
  } catch (error) {
    console.error(error.message);
    process.exitCode = 1;
  }
}
module.exports = { validateClearance };
