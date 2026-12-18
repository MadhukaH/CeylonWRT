// SPDX-License-Identifier: GPL-2.0-only
// Read only regular files from the SDK bundle. Never extract archive paths directly.
const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
const zlib = require('node:zlib');

function unpackBundle(compressed) {
  const tar = zlib.gunzipSync(compressed, { maxOutputLength: 128 * 1024 * 1024 });
  const files = new Map();
  const text = (start, length) => tar.subarray(start, start + length).toString('utf8').split('\0', 1)[0];
  const octal = (start, length) => {
    const value = text(start, length).trim();
    if (!/^[0-7]+$/.test(value)) throw Error('Invalid tar number');
    return parseInt(value, 8);
  };
  let offset = 0;
  while (offset + 512 <= tar.length) {
    const header = tar.subarray(offset, offset + 512);
    if (header.every(byte => byte === 0)) break;
    const expected = octal(offset + 148, 8);
    let checksum = 0;
    for (let i = 0; i < 512; i++) checksum += i >= 148 && i < 156 ? 32 : header[i];
    if (checksum !== expected) throw Error('Invalid tar header checksum');
    const name = text(offset, 100).replace(/^\.\//, '');
    const prefix = text(offset + 345, 155);
    const type = header[156];
    const size = octal(offset + 124, 12);
    offset += 512;
    if (prefix || offset + size > tar.length) throw Error('Invalid tar entry');
    if (type === 53 && (name === '' || name === '.')) {
      if (size) throw Error('Invalid root directory');
    } else {
      if ((type !== 0 && type !== 48) || !(name === 'SHA256SUMS' || /^[A-Za-z0-9+_.~-]+\.apk$/.test(name)) || files.has(name))
        throw Error('Unexpected tar entry: ' + name);
      files.set(name, Buffer.from(tar.subarray(offset, offset + size)));
    }
    offset += Math.ceil(size / 512) * 512;
  }
  const sums = files.get('SHA256SUMS');
  if (!sums) throw Error('Missing checksums');
  const expected = new Map();
  for (const line of sums.toString('ascii').trim().split(/\r?\n/)) {
    const match = /^([a-f0-9]{64})  (?:\.\/)?([A-Za-z0-9+_.~-]+\.apk)$/.exec(line);
    if (!match || expected.has(match[2])) throw Error('Invalid checksum entry');
    expected.set(match[2], match[1]);
  }
  if (!expected.size || files.size !== expected.size + 1) throw Error('Checksum inventory mismatch');
  for (const [name, digest] of expected) {
    const data = files.get(name);
    if (!data || data.subarray(0, 4).toString('ascii') !== 'ADBd' ||
        crypto.createHash('sha256').update(data).digest('hex') !== digest) throw Error('Invalid APK: ' + name);
  }
  return files;
}

if (require.main === module) {
  try {
    const [archive, destination] = process.argv.slice(2);
    if (!archive || !destination) throw Error('Usage: unpack-sdk-apks.cjs ARCHIVE NEW_DIRECTORY');
    const files = unpackBundle(fs.readFileSync(archive));
    fs.mkdirSync(destination, { recursive: false });
    for (const [name, data] of files) fs.writeFileSync(path.join(destination, name), data, { flag: 'wx' });
    console.log('Verified ' + (files.size - 1) + ' SDK APKs');
  } catch (error) {
    console.error(error.message);
    process.exitCode = 1;
  }
}
module.exports = { unpackBundle };
