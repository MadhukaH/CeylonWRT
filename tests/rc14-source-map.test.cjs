// SPDX-License-Identifier: GPL-2.0-only
const test = require('node:test');
const assert = require('node:assert/strict');
const map = require('../config/rc14-source-map.json');
const references = require('../docs/RC14_SOURCE_REFERENCES.json');

test('RC14 references cover every distinct image package', () => {
  assert.equal(map.length, 199);
  assert.equal(new Set(map.map(x => x.name)).size, 199);
  const byName = new Map(references.map(x => [x.name, x]));
  for (const row of map) {
    assert.equal(byName.get(row.name)?.version, row.version);
    if (row.kind === 'sdk-source') continue;
    assert.ok(['openwrt', 'packages', 'luci'].includes(row.repo));
    assert.match(row.revision, /^[a-f0-9]{40}$/);
    assert.match(row.file, /^[A-Za-z0-9_./+-]+$/);
    assert.ok(!row.file.includes('..'));
    if (row.archive) {
      assert.match(row.archive.filename, /^[A-Za-z0-9+_.~-]+$/);
      assert.match(row.archive.sha256, /^[a-f0-9]{64}$/);
    }
  }
});
