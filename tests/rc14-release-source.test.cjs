// SPDX-License-Identifier: GPL-2.0-only
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const crypto = require('node:crypto');
const zlib = require('node:zlib');
const { metadataHash } = require('../scripts/verify-rc14-signed-apks.cjs');
const { fileSha256 } = require('../scripts/check-release-clearance.cjs');
const comparison = require('../docs/RC14_SIGNED_SOURCE_COMPARISON.json');
const provenance = require('../docs/RC14_BINARY_PROVENANCE.json');
const catalog = require('../config/rc14-source-variants.json');
const wifi = require('../docs/RC14_WIFI_SOURCE_MATCH.json');

test('signed source comparison covers exactly the official image packages', () => {
  const installed = provenance.packages.filter(p => p.source.kind === 'openwrt-signed-index');
  const names = new Set(installed.map(p => p.name));
  assert.equal(names.size, 184);
  assert.equal(comparison.packages.length, 184);
  for (const row of comparison.packages) {
    assert.ok(names.delete(row.name));
    assert.equal(row.status, 'signed-identity-matched');
    assert.match(row.apkSha256, /^[a-f0-9]{64}$/);
  }
  assert.equal(names.size, 0);
  const differing = new Set(comparison.packages.filter(p => !p.recipeTreeMatches).map(p => p.recipe));
  assert.equal(catalog.length, differing.size);
  for (const row of catalog) {
    assert.ok(differing.delete(row.recipe));
    assert.ok(row.variants.length);
    for (const v of row.variants) {
      assert.match(v.revision, /^[a-f0-9]{40}$/);
      assert.match(v.tree, /^[a-f0-9]{40}$/);
      assert.match(v.sha256, /^[a-f0-9]{64}$/);
      assert.equal(v.archive, 'variants/' + row.repo + '-' + v.tree + '.tar');
    }
  }
  assert.equal(differing.size, 0);
});

test('Wi-Fi source evidence is bound to the signed package and selected tree', () => {
  const packageRecord = provenance.packages.find(p => p.name === wifi.package);
  const signed = comparison.packages.find(p => p.name === wifi.package);
  const recipe = catalog.find(r => r.recipe === 'package/network/config/wifi-scripts/Makefile');
  assert.equal(wifi.version, packageRecord.version);
  assert.equal(wifi.metadataSha256, packageRecord.source.metadataSha256);
  assert.equal(wifi.apkSha256, signed.apkSha256);
  assert.equal(recipe.variants.length, 1);
  assert.equal(wifi.sourceTree, recipe.variants[0].tree);
  assert.equal(wifi.sourceRevision, recipe.variants[0].revision);
  assert.equal(wifi.sourceArchiveSha256, recipe.variants[0].sha256);
  assert.equal(wifi.files.length, 31);
  assert.equal(new Set(wifi.files.map(f => f.installedPath)).size, 31);
  for (const file of wifi.files) assert.match(file.sha256, /^[a-f0-9]{64}$/);
});

test('APK metadata hash supports compressed and uncompressed blocks', () => {
  const payload = Buffer.from('metadata fixture');
  const header = Buffer.alloc(12);
  header.write('ADB.');
  header.writeUInt32LE(payload.length + 4, 8);
  const adb = Buffer.concat([header, payload]);
  const expected = crypto.createHash('sha256').update(payload).digest('hex');
  assert.equal(metadataHash(adb), expected);
  assert.equal(metadataHash(Buffer.concat([Buffer.from('ADBd'), zlib.deflateRawSync(adb)])), expected);
  assert.throws(() => metadataHash(Buffer.from('bad')));
});

test('large bundle digest is streamed', () => {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'ceylon-hash-'));
  try {
    const bytes = Buffer.alloc(2 * 1024 * 1024 + 17, 42);
    const file = path.join(dir, 'bundle');
    fs.writeFileSync(file, bytes);
    assert.equal(fileSha256(file), crypto.createHash('sha256').update(bytes).digest('hex'));
  } finally {
    fs.rmSync(dir, { recursive: true, force: true });
  }
});
