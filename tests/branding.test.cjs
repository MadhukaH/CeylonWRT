// SPDX-License-Identifier: GPL-2.0-only
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const root = path.resolve(__dirname, '..');
const read = file => fs.readFileSync(path.join(root, file), 'utf8');
test('local CeylonWRT assets and factory identity are present', () => {
  for (const name of ['ceylonwrt-logo.png', 'ceylonwrt-logo-on-dark.png', 'ceylonwrt-icon.png']) {
    const image = fs.readFileSync(path.join(root, 'files/www/luci-static/techdisk', name));
    assert.equal(image.subarray(1, 4).toString(), 'PNG');
    assert.ok(image.length < 256 * 1024);
  }
  assert.match(read('files/etc/banner'), /CeylonWRT/);
  const defaults = read('files/etc/uci-defaults/99-techdisk-defaults');
  assert.ok(defaults.includes("hostname='CeylonWRT'"));
  assert.ok(defaults.includes("ssid CeylonWRT_2.4G"));
  assert.ok(defaults.includes("ssid CeylonWRT_5G"));
});
test('build and release artifact names agree', () => {
  assert.ok(read('.github/workflows/build-firmware.yml').includes('name: ceylonwrt-v'));
  assert.ok(read('.github/workflows/release.yml').includes('expected_artifact="ceylonwrt-'));
  assert.ok(read('scripts/build-firmware.sh').includes('RELEASE_BIN_NAME="CeylonWRT-v'));
  assert.ok(read('scripts/generate-manifest.sh').includes('RELEASE_BIN_NAME="CeylonWRT-v'));
});

test('login background uses a valid separate image declaration', () => {
  const css = read('branding/techdisk.css');
  assert.ok(css.includes('ceylonwrt-logo-on-dark.png'));
  for (const name of ['login-mobile.webp', 'login-desktop.webp']) {
    assert.ok(css.includes(name));
    const image = fs.readFileSync(path.join(root, 'files/www/luci-static/techdisk', name));
    assert.equal(image.subarray(0, 4).toString(), 'RIFF');
    assert.equal(image.subarray(8, 12).toString(), 'WEBP');
  }

  assert.doesNotMatch(css, /background:\s*#[0-9a-f]+\s+linear-gradient/i);
});
test('signed-in styling is staged with a transparent dark-mode mark', () => {
  const css = read('branding/techdisk-admin.css');
  assert.match(css, /background: transparent url\("\/luci-static\/techdisk\/ceylonwrt-icon\.png"\)/);
  assert.match(css, /data-argon-mode="dark"/);
  assert.match(css, /\.dashboard-kpi-row/);
  assert.match(read('scripts/apply-patches.sh'), /branding\/techdisk-admin\.css/);
  assert.match(read('files/www/luci-static/techdisk/ceylonwrt-icon-dark.svg'), /<feColorMatrix/);
});

test('About details and project information use responsive cards', () => {
  const about = read('files/www/luci-static/resources/view/techdisk/about.js');
  const css = read('branding/techdisk-admin.css');
  assert.match(about, /td-device-card/);
  assert.match(about, /td-project-card/);
  assert.match(about, /td-version/);
  assert.match(about, /td-detail/);
  assert.match(css, /\.td-device-card\s*\{/);
  assert.match(css, /\.td-details\s*\{[^}]*display:\s*grid/s);
  assert.match(css, /repeat\(auto-fit, minmax\(min\(100%, 24rem\)/);
  assert.match(css, /overflow-wrap:\s*anywhere/);
});

test('factory system description and multiline notes are provisioned once', () => {
  const defaults = read('files/etc/uci-defaults/99-techdisk-defaults');
  const guard = defaults.indexOf('techdisk.meta.initialized');
  const description = defaults.indexOf("system.@system[0].description='CeylonWRT Home LTE Gateway'");
  const notes = defaults.indexOf("uci set 'system.@system[0].notes=Project: CeylonWRT\n" +
    'Edition: Home LTE Edition\nDevice: TOZED ZLT S12 PRO\nModem: LT72-A\n' +
    "Developer: MadhukaH' || exit 1");
  const commit = defaults.indexOf('uci commit system');
  assert.ok(guard >= 0 && guard < description && description < notes && notes < commit);
});


test('interactive login has a compact ASCII CeylonWRT banner', () => {
  const banner = read('files/etc/banner').replaceAll(String.fromCharCode(13), '');
  assert.ok(banner.includes('| |_| |_|'));
  assert.match(banner, /CeylonWRT \| Home LTE Edition/);
  assert.match(banner, /[_\\/|]/);
  assert.ok([...banner].every(char => char === '\n' || (char.charCodeAt(0) >= 32 && char.charCodeAt(0) <= 126)));
  assert.ok(banner.split('\n').every(line => line.length <= 80));
  assert.ok(read('files/etc/profile.d/techdisk-info.sh').includes('case "$-" in'));
});
