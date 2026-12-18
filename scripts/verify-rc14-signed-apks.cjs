// SPDX-License-Identifier: GPL-2.0-only
// Verify downloaded APK bytes and their metadata against the reviewed image identities.
const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
const zlib = require('node:zlib');
const hash = b => crypto.createHash('sha256').update(b).digest('hex');

function metadataHash(bytes) {
  const magic = bytes.subarray(0, 4).toString('ascii');
  const data = magic === 'ADBd' ? zlib.inflateRawSync(bytes.subarray(4), {
    maxOutputLength: 128 * 1024 * 1024
  }) : bytes;
  if (!['ADBd', 'ADB.'].includes(magic) || data.length < 12) throw Error('Invalid APK header');
  const header = data.readUInt32LE(8);
  const length = header & 0x3fffffff;
  if ((header >>> 30) !== 0 || length < 4 || length + 8 > data.length)
    throw Error('Invalid APK metadata block');
  return hash(data.subarray(12, 8 + length));
}

function metadataFiles(bytes) {
  const data = bytes.subarray(0, 4).toString('ascii') === 'ADBd'
    ? zlib.inflateRawSync(bytes.subarray(4), { maxOutputLength: 128 * 1024 * 1024 }) : bytes;
  const adb = data.subarray(12, 8 + (data.readUInt32LE(8) & 0x3fffffff));
  function object(value) {
    const offset = value & 0x0fffffff;
    if (![0xd, 0xe].includes(value >>> 28) || offset + 4 > adb.length) throw Error('Invalid ADB object');
    const count = adb.readUInt32LE(offset);
    if (!count || offset + count * 4 > adb.length) throw Error('Invalid ADB object size');
    return Array.from({ length: count }, (_, i) => adb.readUInt32LE(offset + i * 4));
  }
  function blob(value) {
    const offset = value & 0x0fffffff;
    const width = ({ 8: 1, 9: 2, 10: 4 })[value >>> 28];
    if (!width) return Buffer.alloc(0);
    const size = adb.readUIntLE(offset, width);
    if (offset + width + size > adb.length) throw Error('Invalid ADB blob');
    return adb.subarray(offset + width, offset + width + size);
  }
  const root = object(adb.readUInt32LE(4));
  const files = new Map();
  for (const dir of object(root[2]).slice(1).map(object)) {
    if (!dir[3]) continue;
    const prefix = blob(dir[1]).toString();
    for (const file of object(dir[3]).slice(1).map(object)) {
      const name = (prefix ? prefix + '/' : '') + blob(file[1]).toString();
      if (!name.startsWith('lib/apk/')) files.set(name, blob(file[5]).toString('hex'));
    }
  }
  return files;
}

async function main() {
  const [directory, output] = process.argv.slice(2);
  if (!directory || !output) throw Error('Usage: verify-rc14-signed-apks.cjs EVIDENCE_DIR OUTPUT');
  const comparison = JSON.parse(fs.readFileSync(path.join(directory, 'signed-source-comparison.json')));
  const provenance = JSON.parse(fs.readFileSync(path.join(directory, 'binary-provenance.json')));
  const wifi = JSON.parse(fs.readFileSync(path.join(directory, 'wifi-source-match.json')));
  const installed = new Map(provenance.packages.filter(p => p.source.kind === 'openwrt-signed-index')
    .map(p => [p.name, p]));
  if (installed.size !== 184 || comparison.packages.length !== 184) throw Error('Invalid package count');
  const results = [];
  async function verify(row) {
    const p = installed.get(row.name);
    if (!p || !/^(packages\/mipsel_24kc\/(base|luci|packages|routing|telephony|video)\/|targets\/ramips\/mt7621\/(packages|kmods\/6\.12\.112-1-[a-f0-9]{32})\/)$/.test(p.source.index) ||
        !/^[A-Za-z0-9+_.~-]+$/.test(p.name + '-' + p.version) ||
        !/^[a-f0-9]{64}$/.test(row.apkSha256)) throw Error('Invalid package reference');
    const name = p.name + '-' + p.version + '.apk';
    const url = 'https://archive.openwrt.org/releases/25.12.6/' + p.source.index + encodeURIComponent(name);
    for (let attempt = 0; attempt < 4; attempt++) {
      try {
        const response = await fetch(url, { signal: AbortSignal.timeout(90000) });
        if (!response.ok) throw Error('HTTP ' + response.status);
        const bytes = Buffer.from(await response.arrayBuffer());
        if (hash(bytes) !== row.apkSha256) throw Error('APK checksum mismatch');
        const metadata = metadataHash(bytes);
        if (metadata !== p.source.metadataSha256 || !metadata.startsWith(p.installedIdentitySha256First160))
          throw Error('Installed metadata mismatch');
        if (p.name === 'wifi-scripts') {
          if (wifi.apkSha256 !== row.apkSha256 || wifi.metadataSha256 !== metadata)
            throw Error('Wi-Fi evidence identity mismatch');
          const files = metadataFiles(bytes);
          if (files.size !== wifi.files.length ||
              wifi.files.some(f => files.get(f.installedPath) !== f.sha256))
            throw Error('Wi-Fi file metadata mismatch');
        }
        return { name: p.name, apkSha256: row.apkSha256, metadataSha256: metadata };
      } catch (error) {
        if (attempt === 3) throw Error(name + ': ' + error.message);
        await new Promise(resolve => setTimeout(resolve, 1000 * (attempt + 1)));
      }
    }
  }
  for (let i = 0; i < comparison.packages.length; i += 6)
    results.push(...await Promise.all(comparison.packages.slice(i, i + 6).map(verify)));
  if (new Set(results.map(p => p.name)).size !== 184) throw Error('Duplicate package');
  results.sort((a, b) => a.name < b.name ? -1 : a.name > b.name ? 1 : 0);
  fs.writeFileSync(output, JSON.stringify(results, null, 2) + '\n');
  console.log('Verified signed APK bytes and installed metadata for', results.length, 'packages');
}

module.exports = { metadataHash, metadataFiles };
if (require.main === module) main().catch(error => { console.error(error.message); process.exitCode = 1; });
