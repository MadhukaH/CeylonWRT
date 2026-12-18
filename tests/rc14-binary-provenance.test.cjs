// SPDX-License-Identifier: GPL-2.0-only
const test = require('node:test');
const assert = require('node:assert/strict');
const report = require('../docs/RC14_BINARY_PROVENANCE.json');
const references = require('../docs/RC14_SOURCE_REFERENCES.json');

test('RC14 binary evidence covers the image manifest and preserves identity links', () => {
  assert.equal(report.packages.length, 199);
  assert.equal(new Set(report.packages.map(p => p.name)).size, 199);
  assert.match(report.firmwareSha256, /^[a-f0-9]{64}$/);
  const refs = new Map(references.map(p => [p.name, p.version]));
  const totals = { official: 0, sdk: 0, regular: 0, links: 0, changed: 0 };
  for (const p of report.packages) {
    assert.equal(refs.get(p.name), p.version);
    assert.match(p.installedIdentitySha256First160, /^[a-f0-9]{40}$/);
    assert.match(p.source.metadataSha256, /^[a-f0-9]{64}$/);
    assert.ok(p.source.metadataSha256.startsWith(p.installedIdentitySha256First160));
    if (p.source.kind === 'openwrt-signed-index') {
      totals.official++;
      assert.ok(report.indexSnapshots.some(i => i.path === p.source.index && i.signatureVerified));
    } else {
      assert.equal(p.source.kind, 'sdk-build-artifact');
      assert.match(p.source.apkSha256, /^[a-f0-9]{64}$/);
      totals.sdk++;
    }
    assert.equal(p.files.missing, 0);
    assert.equal(p.files.skipped, 0);
    assert.equal(p.files.changed, p.files.exceptions.length);
    totals.regular += p.files.regularMatched;
    totals.links += p.files.linksMatched;
    totals.changed += p.files.changed;
  }
  assert.deepEqual(totals, { official: 184, sdk: 15, regular: 1706, links: 186, changed: 15 });
});
