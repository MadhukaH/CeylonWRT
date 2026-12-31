# SPDX-License-Identifier: GPL-2.0-only
"""Read-only validation of candidate evidence. Never approves or assembles a release."""
import base64
import csv
import hashlib
import json
import lzma
from pathlib import Path
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def require(ok, label):
    if not ok:
        raise ValueError(label)


def sha(p):
    with p.open('rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def indexed(rows, versions):
    require(len(rows) == len(versions), 'Package count')
    result = {row['name']: row for row in rows}
    require(set(result) == set(versions), 'Missing or duplicate package')
    require(all(row['version'] == versions[n] for n, row in result.items()), 'Version mismatch')
    return result


def review(build, sdk, read):
    cfg = json.loads((ROOT/'config/stable-inputs.json').read_text())
    if cfg.get('evidence_schema') == 'v2-two-snapshot':
        return review_v2(cfg, build, sdk, read)
    for path, expected in cfg['pins'].items():
        if path.startswith('build/'):
            require(sha(build/path[6:]) == expected, path)
    info = json.loads((build/'build-info.json').read_text())
    image, = build.glob('*.bin')
    require(info['version'] == '1.0.0' and info['openwrt_release'] == '25.12.7'
            and info['device_profile'] == 'tozed_zlt-s12-pro'
            and info['git_commit'] == cfg['commit'] and info['sysupgrade_file'] == image.name
            and sha(image) == info['sysupgrade_sha256'] == cfg['firmware_sha256'], 'Wrong candidate')
    require(sha(sdk/'sdk-source.tar.gz') == cfg['pins']['build/sdk-source.tar.gz'], 'SDK archive')
    lines = (build/'package-manifest.txt').read_text().splitlines()
    versions = dict(line.split(' - ', 1) for line in lines)
    require(len(lines) == len(versions) == cfg['package_count'] == 199, 'Manifest')
    docs = ROOT/'docs'
    prov = json.loads((docs/'STABLE_BINARY_PROVENANCE.json').read_text())
    require(prov['gitCommit'] == cfg['commit'] and prov['firmwareSha256'] == cfg['firmware_sha256'], 'Provenance')
    packages = indexed(prov['packages'], versions)
    comparison = indexed(json.loads((docs/'STABLE_FILE_COMPARISON.json').read_text()), versions)
    table = docs/'STABLE_SOURCE_REVIEW.json'
    require(sha(table) == cfg['review_sha256'], 'Source review pin')
    rights = indexed(json.loads(table.read_text()), versions)
    with (docs/'STABLE_SOURCE_TRACE.csv').open(encoding='utf-8', newline='') as f:
        trace = list(csv.DictReader(f))
    require(len(trace) == len(versions) and
            {r['Package']: r['Version'] for r in trace} == versions, 'Trace inventory')
    for r in trace:
        n = r['Package']
        require(r['Declaration'] == rights[n]['license'] and
                r['Recipe tree'] in rights[n]['source'] and r['Recipe'] and
                r['Decision boundary'], 'Source trace mismatch: ' + n)
    radios = {
        'mt7603_e1.bin': 'e1d9cabeeb7d1539ea94665f3e7527968166552e9fc28171e0af7dbaa34ac3a5',
        'mt7603_e2.bin': '1710d02af192d2a274459c76d15d180d84c44bc7811e7e6f3c271245a8bbe5c9',
        'mt7662.bin': 'c1ae4cb3901289a346555f7a06c7749ca3f5a27348db0365996581f1b496a8c7',
        'mt7662_rom_patch.bin': '6f0e871268f6e4d99196d90d89bcc09fe493d010366260a2cfcaa5dd66095f8c',
    }
    for filename, expected in radios.items():
        require(hashlib.sha256(read('lib/firmware/'+filename)).hexdigest() == expected, filename)
    require(sha(ROOT/'licenses/MediaTek-Ralink-firmware.txt') ==
            '77c0eb6b7915fdb17b328c1eff3d2074bff2025e88603ac59e01ffc07ba0b541', 'Radio terms')
    print('Verified 199 trace rows and four radio firmware hashes')
    db = []
    for block in read('lib/apk/db/installed').decode().split('\n\n'):
        row = dict(line.split(':', 1) for line in block.splitlines() if line[:2] in ('P:', 'V:', 'L:', 'C:'))
        if 'P' in row:
            db.append(row)
    require(len(db) == 199 and {r['P']: r['V'] for r in db} == versions, 'ROM database')
    wanted = set()
    for row in db:
        n = row['P']
        p, c, r = packages[n], comparison[n], rights[n]
        require(c['missing'] == c['skipped'] == 0 and r['license'] == row['L']
                and r['firmware_sha256'] == cfg['firmware_sha256'] and r['source'] and r['notices'], n)
        require(row['C'].startswith('Q1') and base64.b64decode(row['C'][2:], validate=True).hex()
                == p['installedIdentity'] and len(p['installedIdentity']) == 40, n)
        origin, = p['sdk'] + p['official']
        require(origin['identity'].startswith(p['installedIdentity']), n)
        if p['sdk']:
            filename = n + '-' + row['V'] + '.apk'
            require(origin['file'] == filename and sha(sdk/filename) == p['apkSha256'], n)
            wanted.add(filename)
    require(wanted == {p.name for p in sdk.glob('*.apk')} and len(wanted) == 16, 'SDK set')
    print('Verified 199 installed records, declared licenses and metadata prefixes, 16 SDK hashes')
    print('Pending rights decisions:', sum(r['decision'] != 'approved' or r['reviewed'] is not True
                                            for r in rights.values()))
    shadow = read('etc/shadow').splitlines()
    root, = [line for line in shadow if line.startswith(b'root:')]
    print('Factory root field unset:', not root.split(b':')[1])
    print('rpcd uses root shadow:', b'$p$root' in read('etc/config/rpcd'))
    require(b'/etc/shadow' in read('etc/init.d/ttyd'), 'Terminal password guard')
    require(not root.split(b':')[1], 'Unexpected root credential')
    for name in ('usr/lib/first-login.sh', 'usr/share/first-login/cgi-bin/enroll',
                 'usr/share/first-login/index.html', 'usr/share/first-login/setup.js'):
        require(read(name) == (ROOT/'files'/name).read_bytes(), name)
    for name in ('dropbear', 'rpcd', 'uhttpd', 'console'):
        path = 'usr/libexec/login.sh' if name == 'console' else 'etc/init.d/' + name
        script = read(path)
        require(b'. /usr/lib/first-login.sh' in script and b'$(root_state)' in script, name)
        require(hashlib.sha256(script).hexdigest() in
                [change['rom_sha256'] for row in comparison.values()
                 for change in row['changes'] if change['file'] == path], path)
    print('Verified factory setup assets and four ROM guards')
    brand = json.loads((docs/'STABLE_BRANDING.json').read_text())
    require(brand['firmware_sha256'] == cfg['firmware_sha256'] and len(brand['sha256']) == 8,
            'Branding review scope')
    for filename, digest in brand['sha256'].items():
        require(Path(filename).name == filename and
                hashlib.sha256(read('www/luci-static/techdisk/'+filename)).hexdigest() == digest, filename)
    require(sha(docs/'STABLE_PARTIAL_NOTICES.txt') == "4fbf700d6034cc8c7b6501ea3e25c304071c37afca5b1828122dd6d544083034", 'Phase 62 notices')
    report = docs/'STABLE_PHASE63.json'
    require(sha(report) == '9e70b4639447e0d2792648670581a697145ca85a69243c32863b4f09c161df51', 'Phase 63 review')
    phase = json.loads(report.read_bytes())
    require(phase['firmware_sha256'] == cfg['firmware_sha256'] and
            sha(docs/'STABLE_PHASE63_NOTICES.txt') == phase['notices_sha256'], 'Phase 63 scope')
    decisions = {row['name']: row for row in json.loads((docs/'STABLE_SOURCE_REVIEW.json').read_bytes())}
    current = docs/'STABLE_PHASE64.json'
    require(sha(current) == '70be73d7c1a27ae6d9b0cd8d4d0df9479be726b1da1c94630138c060afe5e887', 'Phase 64 review')
    update = json.loads(current.read_bytes())
    require(update['firmware_sha256'] == cfg['firmware_sha256'] and
            sha(docs/'STABLE_PHASE64_NOTICES.txt') == update['notices_sha256'], 'Phase 64 scope')
    prior_pending = {n for n, item in phase['packages'].items() if item['status'] == 'pending'}
    require(set(update['packages']) == prior_pending, 'Incomplete Phase 64 coverage')
    latest = docs/'STABLE_PHASE65.json'
    require(sha(latest) == 'cae247918af1d9675f3d35ac2d718e38f368814b11abcda51c268fa161f452db', 'Phase 65 review')
    ledger = json.loads(latest.read_bytes())
    require(ledger['firmware_sha256'] == cfg['firmware_sha256'] and
            sha(docs/'STABLE_PHASE65_NOTICES.txt') == ledger['notices_sha256'], 'Phase 65 scope')
    outstanding = {n for n, item in update['packages'].items() if item['status'] == 'pending'}
    require(set(ledger['packages']) == outstanding, 'Incomplete Phase 65 coverage')
    reconstruction = docs/'STABLE_PHASE66.json'
    require(sha(reconstruction) == '086dd9e4d3efe1ac1aa9639fc50b7fc718f79aa11359e7a684aca20f777f0ced', 'Phase 66 review')
    reviewed = json.loads(reconstruction.read_bytes())
    require(reviewed['firmware_sha256'] == cfg['firmware_sha256'] and
            sha(docs/'STABLE_PHASE66_NOTICES.txt') == reviewed['notices_sha256'], 'Phase 66 scope')
    remaining = {n for n, item in ledger['packages'].items() if item['status'] == 'pending'}
    require(set(reviewed['packages']) == remaining, 'Incomplete Phase 66 coverage')
    record_path = docs/'STABLE_PHASE67.json'
    require(sha(record_path) == '15ea9e6cff748c7dca591389068da796a23a67e5dda81a0b063b38fbe186dc79', 'Phase 67 review')
    current_review = json.loads(record_path.read_bytes())
    require(current_review['firmware_sha256'] == cfg['firmware_sha256'] and
            sha(docs/'STABLE_PHASE67_NOTICES.txt') == current_review['notices_sha256'], 'Phase 67 scope')
    open_names = {n for n, item in reviewed['packages'].items() if item['status'] == 'pending'}
    require(set(current_review['packages']) == open_names, 'Incomplete Phase 67 coverage')
    checks = current_review['build']
    for path, font in checks['fonts'].items():
        require(reviewed['packages']['luci-theme-argon']['font_hashes'][path] == font['sha256'], path)
    image_bytes = image.read_bytes()
    require(hashlib.sha256(image_bytes).hexdigest() == cfg['firmware_sha256'], 'Candidate identity')
    kernel = checks['kernel']
    end = 64 + int.from_bytes(image_bytes[12:16], 'big')
    require(image_bytes[end:end + 4] == b'hsqs', 'Kernel boundary')
    decoder = lzma.LZMADecompressor(format=lzma.FORMAT_ALONE, memlimit=64000000)
    unpacked = decoder.decompress(image_bytes[kernel['offset']:end], max_length=32000000)
    require(hashlib.sha256(unpacked).hexdigest() == kernel['sha256'] and
            kernel['banner'].encode() in unpacked, 'Kernel and toolchain evidence')
    for name, entry in phase['packages'].items():
        row = decisions[name]
        require(entry['declared'] == row['license'], name)
        if name in prior_pending:
            entry = update['packages'][name]
            require(entry['declaration'] == row['license'], name)
        if name in outstanding:
            assessment = ledger['packages'][name]
            require(assessment['declared'] == row['license'] and
                    assessment['sources'] == list(row['source']) and
                    set(assessment['dynamic']).issubset(entry['files']), name)
            for libs in assessment['dynamic'].values():
                for lib in libs:
                    providers = assessment['providers'][lib]
                    require(len(providers) == 1 and providers[0] in decisions, lib)
            entry = dict(entry, status=assessment['status'], assessment=assessment['assessment'])
        if name in remaining:
            record = reviewed['packages'][name]
            require(record['source'] == row['source'], name)
            for field in ('replayed', 'font_hashes'):
                for path, digest in record.get(field, {}).items():
                    require(entry['files'].get(path) == digest, path)
            if record['status'] == 'approved':
                require(record['units'] and set(record['changes']) == set(record['replayed']), name)
            entry = dict(entry, status=record['status'], assessment=record['assessment'])
        if name in open_names:
            detail = current_review['packages'][name]
            require(detail['sources'] == row['source'] and
                    set(detail['elf']).issubset(entry['files']), name)
            if detail['status'] == 'approved':
                require(detail['inputs'] and not detail['changes'], name)
            entry = dict(entry, status=detail['status'], assessment=detail['assessment'])
        require(entry['status'] == row['decision'] and
                row['reviewed'] is (entry['status'] == 'approved'), name)
        if entry['status'] == 'approved':
            require(row['reviewed'] and row['scope'] == entry['assessment'] and entry['files'], name)
        for path, digest in entry['files'].items():
            require(hashlib.sha256(read(path)).hexdigest() == digest, path)
    print('Verified Phase 63 through 67 inventory and scoped payloads')
    print('Evidence only. This job does not establish first-login enforcement or release approval.')


def review_v2(cfg, build, sdk, read):
    for path, expected in cfg['pins'].items():
        if path.startswith('build/'):
            require(sha(build/path[6:]) == expected, path)
    info = json.loads((build/'build-info.json').read_text())
    image, = build.glob('*.bin')
    require(info['version'] == '1.0.0' and info['openwrt_release'] == '25.12.7'
            and info['device_profile'] == 'tozed_zlt-s12-pro'
            and info['git_commit'] == cfg['commit'] and info['sysupgrade_file'] == image.name
            and sha(image) == info['sysupgrade_sha256'] == cfg['firmware_sha256'], 'Wrong candidate')
    require(sha(sdk/'sdk-source.tar.gz') == cfg['pins']['build/sdk-source.tar.gz'], 'SDK archive')
    lines = (build/'package-manifest.txt').read_text().splitlines()
    versions = dict(line.split(' - ', 1) for line in lines)
    require(len(lines) == len(versions) == cfg['package_count'] == 199, 'Manifest')
    expected_sdk_count = cfg.get('sdk_package_count', 20)
    sdk_apks = {p.name: p for p in sdk.glob('*.apk')}
    require(len(sdk_apks) == expected_sdk_count, f'Expected {expected_sdk_count} SDK APKs')
    for required_sdk in ('cgi-io-2026.07.21~31cb3c89-r2.apk', 'mtd-28.apk',
                         'librrd1-1.0.50-r8.apk', 'rrdtool1-1.0.50-r8.apk', 'ttyd-1.7.7-r2.apk'):
        require(required_sdk in sdk_apks, 'Missing remediated SDK APK: ' + required_sdk)
    radios = {
        'mt7603_e1.bin': 'e1d9cabeeb7d1539ea94665f3e7527968166552e9fc28171e0af7dbaa34ac3a5',
        'mt7603_e2.bin': '1710d02af192d2a274459c76d15d180d84c44bc7811e7e6f3c271245a8bbe5c9',
        'mt7662.bin': 'c1ae4cb3901289a346555f7a06c7749ca3f5a27348db0365996581f1b496a8c7',
        'mt7662_rom_patch.bin': '6f0e871268f6e4d99196d90d89bcc09fe493d010366260a2cfcaa5dd66095f8c',
    }
    for filename, expected in radios.items():
        require(hashlib.sha256(read('lib/firmware/'+filename)).hexdigest() == expected, filename)
    require(sha(ROOT/'licenses/MediaTek-Ralink-firmware.txt') ==
            '77c0eb6b7915fdb17b328c1eff3d2074bff2025e88603ac59e01ffc07ba0b541', 'Radio terms')
    db = []
    for block in read('lib/apk/db/installed').decode().split('\n\n'):
        row = dict(line.split(':', 1) for line in block.splitlines() if line[:2] in ('P:', 'V:', 'L:', 'C:'))
        if 'P' in row:
            db.append(row)
    require(len(db) == 199 and {r['P']: r['V'] for r in db} == versions, 'ROM database')
    shadow = read('etc/shadow').splitlines()
    root_line, = [line for line in shadow if line.startswith(b'root:')]
    require(not root_line.split(b':')[1], 'Unexpected root credential')
    require(b'$p$root' in read('etc/config/rpcd'), 'rpcd shadow auth')
    require(b'/etc/shadow' in read('etc/init.d/ttyd'), 'Terminal password guard')
    for name in ('usr/lib/first-login.sh', 'usr/share/first-login/cgi-bin/enroll',
                 'usr/share/first-login/index.html', 'usr/share/first-login/setup.js'):
        require(read(name) == (ROOT/'files'/name).read_bytes(), name)
    for name in ('dropbear', 'rpcd', 'uhttpd', 'console'):
        path = 'usr/libexec/login.sh' if name == 'console' else 'etc/init.d/' + name
        script = read(path)
        require(b'. /usr/lib/first-login.sh' in script and b'$(root_state)' in script, name)
    # Phase 72 & 74A positive + negative ROM rights assertions
    librrd = read('usr/lib/librrd.so.0.0.0')
    require(b'gdLucida' not in librrd and b'Bigelow' not in librrd, 'Residual Lucida in librrd')
    mtd_bin = read('sbin/mtd')
    require(b'RSA Data Security' not in mtd_bin and b'md5_begin' in mtd_bin, 'mtd MD5 remediation')
    require(len(read('usr/libexec/cgi-io')) > 0, 'cgi-io binary')
    require(hashlib.sha256(read('usr/share/3ginfo-lite/mccmnc.dat')).hexdigest() ==
            '48e7a908ca6a1698e4643ccbed15229ee27d5ab23668b3a344c3f3722bc55cdc', 'mccmnc.dat')
    require(len(read('www/luci-static/argon/fonts/CeylonText.woff2')) > 0 and
            len(read('www/luci-static/argon/fonts/CeylonDisplay.woff2')) > 0, 'Ceylon OFL fonts')
    print(f'Verified v2 candidate: 199 packages, {expected_sdk_count} SDK APKs, 4 radios, security guards & Phase 72/74A remediations')
    print('Evidence only. This job does not establish first-login enforcement or release approval.')


if __name__ == '__main__':
    build, sdk = map(Path, sys.argv[1:])
    image, = build.glob('*.bin')
    cfg = json.loads((ROOT/'config/stable-inputs.json').read_text())
    require(sha(image) == cfg['firmware_sha256'], 'Unreviewed image')
    with tempfile.TemporaryDirectory() as tmp:
        data = image.read_bytes()
        sq = Path(tmp)/'root.sqfs'
        sq.write_bytes(data[data.index(b'hsqs'):])
        review(build, sdk, lambda name: subprocess.check_output(['unsquashfs', '-cat', sq, name]))
