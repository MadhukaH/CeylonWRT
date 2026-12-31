// Verify the installed APKv3 identity as well as the full archived file hash.
const {metadataHash} = require('./verify-rc14-signed-apks.cjs');
const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
const root = process.argv[2];
const rows = JSON.parse(fs.readFileSync(path.join(root, 'packages.json')));
for (const row of rows) {
  const bytes = fs.readFileSync(path.join(root, 'apks', row.file));
  const id = 'Q1' + Buffer.from(metadataHash(bytes), 'hex').subarray(0, 20).toString('base64');
  if (id !== row.C || crypto.createHash('sha256').update(bytes).digest('hex') !== row.sha256)
    throw Error('APK identity mismatch: ' + row.P);
}
console.log('Verified installed identities:', rows.length);
