#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Exercise factory CGI in disposable MIPS userspace, without procd or WAN."""
import hashlib
import json
from pathlib import Path
import secrets
import subprocess as sp
import sys
import tempfile

image, = Path(sys.argv[1]).glob('*.bin')
raw = image.read_bytes()
if hashlib.sha256(raw).hexdigest() != json.loads(Path('config/stable-inputs.json').read_text())['firmware_sha256']:
    raise SystemExit('Image mismatch')
with tempfile.TemporaryDirectory() as tmp:
    sq = Path(tmp)/'rom'
    sq.write_bytes(raw[raw.index(b'hsqs'):])
    root = Path(tmp)/'fs'
    sp.run(['unsquashfs','-no-xattrs','-d',root,sq,'bin','sbin','lib','usr','etc','tmp','var'],check=True)
    tag = 'enrollment-' + secrets.token_hex(6)
    archive = sp.check_output(['tar','--owner=0','--group=0','-C',root,'-cf','-','.'])
    sp.run(['docker','import','--platform=linux/mipsle','-',tag],input=archive,check=True)

def docker(*args, **kw):
    return sp.check_output(['docker',*args],timeout=45,**kw)

try:
    docker('run','--platform=linux/mipsle','--network=none','--cap-drop=ALL',
           '--security-opt=no-new-privileges','--pids-limit=64','--memory=256m',
           '--name',tag,'-d',tag,'/bin/sleep','240')

    def shell(cmd, body=b''):
        return docker('exec','-i',tag,'/bin/sh','-c',cmd,input=body)

    def request(body=b'', tls='on'):
        method = 'POST' if body else 'GET'
        return shell(f'HTTPS={tls} HTTP_HOST=192.168.2.1 REQUEST_METHOD={method} '
                     f'CONTENT_TYPE=application/octet-stream CONTENT_LENGTH={len(body)} '
                     '/bin/sh /usr/share/first-login/cgi-bin/enroll',body).split(b'\r\n\r\n')[-1]

    # Simulate the board network configuration. No init system in this container.
    shell("printf \"config interface 'lan'\\n option ipaddr '192.168.2.1'\\n\" >/etc/config/network")
    state = '. /usr/lib/first-login.sh; root_state'
    assert shell(state).strip()==b'empty'
    assert request(tls='off')==b'Denied'
    token=request()
    assert len(token)==36
    secret=secrets.token_hex(16).encode()
    post=b'\n'.join([token,secret,secret,b''])
    assert request(post.replace(token,b'x'*36))==b'Denied'
    assert request(post.replace(secret,b'short'))==b'Denied'
    assert shell(state).strip()==b'empty'
    assert request(post)==b'saved'
    assert shell(state).strip()==b'ready'
    digest=shell('sha256sum /etc/shadow')
    assert request()==request(post)==b'Denied'
    docker('restart','-t','1',tag)
    assert shell(state).strip()==b'ready'
    assert shell('sha256sum /etc/shadow')==digest and request()==b'Denied'
    print('MIPS CGI, UCI, BusyBox passwd, replay denial and container restart passed')
finally:
    sp.run(['docker','rm','-f',tag],check=False)
    sp.run(['docker','image','rm',tag],check=True)
