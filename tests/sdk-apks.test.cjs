// SPDX-License-Identifier: GPL-2.0-only
const test = require('node:test');
const assert = require('node:assert/strict');
const crypto = require('node:crypto');
const zlib = require('node:zlib');
const { unpackBundle } = require('../scripts/unpack-sdk-apks.cjs');

function archive(entries) {
  const blocks = [];
  for (const [name, content, type = '0'] of entries) {
    const data = Buffer.from(content), header = Buffer.alloc(512);
    header.write(name, 0, 100);
    header.write('0000644\0', 100, 8);
    header.write('0000000\0', 108, 8);
    header.write('0000000\0', 116, 8);
    header.write(data.length.toString(8).padStart(11, '0') + '\0', 124, 12);
    header.write('00000000000\0', 136, 12);
    header.fill(32, 148, 156);
    header.write(type, 156, 1);
    header.write('ustar\0', 257, 6);
    const checksum = [...header].reduce((sum, byte) => sum + byte, 0);
    header.write(checksum.toString(8).padStart(6, '0') + '\0 ', 148, 8);
    blocks.push(header, data, Buffer.alloc((512 - data.length % 512) % 512));
  }
  return zlib.gzipSync(Buffer.concat([...blocks, Buffer.alloc(1024)]));
}
const apk = Buffer.from('ADBdexample');
const digest = crypto.createHash('sha256').update(apk).digest('hex');
const sums = Buffer.from(digest + '  ./example.apk\n');

test('verifies a complete SDK bundle', () => {
  const files = unpackBundle(archive([['./', '', '5'], ['./example.apk', apk], ['./SHA256SUMS', sums]]));
  assert.deepEqual(files.get('example.apk'), apk);
});

test('rejects modified APKs, unsafe paths, links and duplicates', () => {
  assert.throws(() => unpackBundle(archive([['example.apk', 'ADBdchanged'], ['SHA256SUMS', sums]])));
  assert.throws(() => unpackBundle(archive([['../example.apk', apk], ['SHA256SUMS', sums]])));
  assert.throws(() => unpackBundle(archive([['example.apk', '', '2'], ['SHA256SUMS', sums]])));
  assert.throws(() => unpackBundle(archive([['example.apk', apk], ['example.apk', apk], ['SHA256SUMS', sums]])));
  assert.throws(() => unpackBundle(archive([['example.apk', apk], ['SHA256SUMS', '']])));
});
