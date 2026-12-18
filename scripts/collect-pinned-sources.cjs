// SPDX-License-Identifier: GPL-2.0-only
// Collect pinned recipe snapshots and hash-verified upstream archive candidates.
const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
const { spawnSync } = require('node:child_process');
const { Readable, Transform } = require('node:stream');
const { pipeline } = require('node:stream/promises');

const snapshots = {
  openwrt: 'c6ff76ebae372a9c15142a272f3b4f7b0867c960',
  packages: '868c80ad01237ef3a7abb7cc7e4dce32647fd978',
  luci: '4574ce50db23612dffab7edd4ea2c3ac4bdc72c6'
};
const target = '981c978eff636fc7d81f0ed17b00e2a6317c949a';
const hash = value => crypto.createHash('sha256').update(value).digest('hex');
function git(dir, args, options = {}) {
  const result = spawnSync('git', ['-C', dir, ...args], { encoding: 'utf8', maxBuffer: 8e6, ...options });
  if (result.status !== 0) throw Error('Git failed: ' + args[0] + ' ' + (result.stderr || '').slice(0, 300));
  return result.stdout;
}
function archive(dir, revision, paths, destination) {
  const fd = fs.openSync(destination, 'wx');
  try {
    git(dir, ['archive', '--format=tar', revision, '--', ...paths], { stdio: ['ignore', fd, 'pipe'] });
  } finally { fs.closeSync(fd); }
}
async function download(item, dir) {
  const { filename, sha256 } = item;
  if (!/^[A-Za-z0-9+_.~-]+$/.test(filename) || !/^[a-f0-9]{64}$/.test(sha256)) throw Error('Invalid archive pin');
  const dest = path.join(dir, filename);
  const mirrors = ['https://sources.cdn.openwrt.org/', 'https://sources.openwrt.org/'];
  for (let attempt = 1; attempt <= 4; attempt++) {
    try {
      const response = await fetch(mirrors[(attempt - 1) % mirrors.length] + encodeURIComponent(filename),
        { signal: AbortSignal.timeout(180000) });
      if (!response.ok || !response.body) throw Error('HTTP ' + response.status);
      const digest = crypto.createHash('sha256');
      const meter = new Transform({ transform(chunk, _, cb) { digest.update(chunk); cb(null, chunk); } });
      await pipeline(Readable.fromWeb(response.body), meter, fs.createWriteStream(dest + '.partial'));
      if (digest.digest('hex') !== sha256) throw Error('SHA-256 mismatch');
      fs.renameSync(dest + '.partial', dest);
      return;
    } catch (error) {
      fs.rmSync(dest + '.partial', { force: true });
      if (attempt === 4) throw error;
      await new Promise(resolve => setTimeout(resolve, attempt * 2000));
    }
  }
}
async function main() {
  const [mapFile, work, output] = process.argv.slice(2);
  if (!mapFile || !work || !output) throw Error('Usage: collect-pinned-sources.cjs MAP WORK OUTPUT');
  const rows = JSON.parse(fs.readFileSync(mapFile, 'utf8'));
  if (rows.length !== 199 || new Set(rows.map(x => x.name)).size !== 199) throw Error('Invalid RC14 map');
  for (const sub of ['recipes', 'downloads', 'notices']) fs.mkdirSync(path.join(output, sub), { recursive: true });
  fs.mkdirSync(work, { recursive: true });
  const repos = {};
  for (const [name, revision] of Object.entries(snapshots)) {
    const dir = path.join(work, name);
    fs.mkdirSync(dir);
    git(dir, ['init', '-q']);
    git(dir, ['remote', 'add', 'origin', 'https://github.com/openwrt/' + name + '.git']);
    git(dir, ['fetch', '--depth', '1500', 'origin', revision]);
    repos[name] = dir;
  }
  const snapshotsByKey = new Map(), noticesByRevision = new Map(), archives = new Map();
  for (const row of rows) {
    if (row.kind === 'sdk-source') continue;
    if (!repos[row.repo] || !/^[a-f0-9]{40}$/.test(row.revision) ||
        !/^[A-Za-z0-9_./+-]+$/.test(row.file) || row.file.includes('..')) throw Error('Invalid recipe pin');
    const dir = path.posix.dirname(row.file);
    const key = [row.repo, row.revision, dir].join('/');
    if (!snapshotsByKey.has(key)) {
      const file = 'recipes/' + hash(key) + '.tar';
      archive(repos[row.repo], row.revision, [dir], path.join(output, file));
      snapshotsByKey.set(key, file);
    }
    row.recipe_snapshot = snapshotsByKey.get(key);
    const noticeKey = row.repo + '/' + row.revision;
    if (!noticesByRevision.has(noticeKey)) {
      const entries = git(repos[row.repo], ['ls-tree', '--name-only', row.revision]).split('\n')
        .filter(name => /^(LICENSES?|COPYING|NOTICE|COPYRIGHT)$/.test(name));
      if (!entries.length) throw Error('Missing repository license notices: ' + noticeKey);
      const file = 'notices/' + hash(noticeKey) + '.tar';
      archive(repos[row.repo], row.revision, entries, path.join(output, file));
      noticesByRevision.set(noticeKey, file);
    }
    row.repository_notices = noticesByRevision.get(noticeKey);
    if (row.archive) {
      const previous = archives.get(row.archive.filename);
      if (previous && previous.sha256 !== row.archive.sha256) throw Error('Conflicting archive hashes');
      archives.set(row.archive.filename, row.archive);
    }
  }
  archive(repos.openwrt, target, ['include', 'scripts', 'rules.mk', 'target/linux/generic',
    'target/linux/ramips', 'package/kernel/linux', 'package/libs/toolchain',
    'toolchain/musl', 'toolchain/gcc'], path.join(output, 'target-build-recipes.tar'));
  const failures = [];
  const items = [...archives.values()];
  for (let i = 0; i < items.length; i += 8) {
    await Promise.all(items.slice(i, i + 8).map(async item => {
      try { await download(item, path.join(output, 'downloads')); }
      catch (error) {
        failures.push({ ...item, error: error.message });
        console.error('Source verification failed:', item.filename, error.message);
      }
    }));
  }
  fs.writeFileSync(path.join(output, 'recipe-comparison.json'), JSON.stringify({
    packages: rows, download_failures: failures,
    notice: 'Pinned recipe and upstream archive candidates. Exact binary provenance and all notices require review.'
  }, null, 2) + '\n');
  console.log('Recipe snapshots:', snapshotsByKey.size, 'verified upstream archives:', items.length - failures.length,
    'download failures:', failures.length);
  if (failures.length) throw Error('Some pinned source archives could not be verified');
}
main().catch(error => { console.error(error.message); process.exitCode = 1; });
