// SPDX-License-Identifier: GPL-2.0-only
// Compare the built image manifest with OpenWrt buildroot recipe metadata.
const fs = require('node:fs');
function imageManifest(text) {
  return text.trim().split(/\r?\n/).map(line => {
    const match = /^([A-Za-z0-9+_.-]+) - (\S+)$/.exec(line);
    if (!match) throw Error('Invalid image manifest line');
    return { name: match[1], version: match[2] };
  });
}
function recipeMetadata(text) {
  const entries = [];
  let recipe = '', current = null;
  const finish = () => { if (current?.name) entries.push(current); current = null; };
  for (const line of text.split(/\r?\n/)) {
    if (line.startsWith('Source-Makefile: ')) { finish(); recipe = line.slice(17); }
    else if (line.startsWith('Package: ')) { finish(); current = { name: line.slice(9), recipe }; }
    else if (line === '@@') finish();
    else if (current && line.startsWith('Version: ')) current.version = line.slice(9);
    else if (current && line.startsWith('License: ')) current.license = line.slice(9);
    else if (current && line.startsWith('Source: ')) current.source = line.slice(8);
  }
  finish();
  return entries;
}
function compare(manifest, recipes) {
  const byName = new Map();
  for (const recipe of recipes) {
    const list = byName.get(recipe.name) || [];
    list.push(recipe); byName.set(recipe.name, list);
  }
  return manifest.map(pkg => {
    const candidates = byName.get(pkg.name) || [];
    const match = candidates.find(x => x.version === pkg.version);
    return { ...pkg, status: match ? 'version-match' : candidates.length ? 'version-mismatch' : 'recipe-missing',
      recipe: match || null, candidates: match ? undefined : candidates };
  });
}
if (require.main === module) {
  try {
    const [manifest, metadata, output] = process.argv.slice(2);
    if (!manifest || !metadata || !output) throw Error('Usage: check-source-inventory.cjs MANIFEST PACKAGEINFO OUTPUT');
    const report = compare(imageManifest(fs.readFileSync(manifest, 'utf8')), recipeMetadata(fs.readFileSync(metadata, 'utf8')));
    fs.writeFileSync(output, JSON.stringify(report, null, 2) + '\n');
    const matches = report.filter(x => x.status === 'version-match').length;
    console.log('Recipe version matches: ' + matches + '/' + report.length);
    console.log('Version matches are evidence for review, not release clearance.');
  } catch (error) { console.error(error.message); process.exitCode = 1; }
}
module.exports = { imageManifest, recipeMetadata, compare };
