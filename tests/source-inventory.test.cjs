// SPDX-License-Identifier: GPL-2.0-only
const test = require('node:test');
const assert = require('node:assert/strict');
const { imageManifest, recipeMetadata, compare } = require('../scripts/check-source-inventory.cjs');

test('compares exact versions and preserves recipe and license evidence', () => {
  const manifest = imageManifest('foo - 1-r2\nbar - 3-r1\nmissing - 1-r0\n');
  const recipes = recipeMetadata('Source-Makefile: package/foo/Makefile\nPackage: foo\nVersion: 1-r2\nLicense: MIT\n@@\nPackage: bar\nVersion: 2-r1\n@@\n');
  const result = compare(manifest, recipes);
  assert.deepEqual(result.map(x => x.status), ['version-match', 'version-mismatch', 'recipe-missing']);
  assert.equal(result[0].recipe.recipe, 'package/foo/Makefile');
  assert.equal(result[0].recipe.license, 'MIT');
  assert.equal(result[1].candidates[0].version, '2-r1');
});

test('rejects malformed manifest entries', () => {
  assert.throws(() => imageManifest('foo - 1-r2\ninvalid entry'), /Invalid/);
});
