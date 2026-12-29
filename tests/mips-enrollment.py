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
    sp.run(['unsquashfs','-no-xattrs','-d',root,sq,'bin','sbin','lib','usr','etc','tmp','var','www'],check=True)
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
    # Restore the extracted blank shadow by using a second disposable instance.
    docker('rm','-f',tag)
    docker('run','--platform=linux/mipsle','--network=none','--cap-drop=ALL',
           '--security-opt=no-new-privileges','--pids-limit=64','--memory=256m',
           '--name',tag,'-d',tag,'/bin/sleep','240')
    pid = docker('inspect','-f','{{.State.Pid}}',tag).decode().strip()
    with tempfile.TemporaryDirectory() as tmp:
        cert = Path(tmp)/'uhttpd.crt'
        key = Path(tmp)/'uhttpd.key'
        sp.run(['openssl','req','-newkey','rsa:2048','-nodes','-x509','-days','1',
                '-subj','/CN=localhost','-addext','subjectAltName=IP:127.0.0.1',
                '-keyout',key,'-out',cert],check=True,stderr=sp.DEVNULL)
        for f in (cert,key):
            shell('umask 077; cat >/etc/'+f.name, f.read_bytes())
        shell('cat >/etc/rc.common; chmod 755 /etc/rc.common',Path('tests/enrollment-rc').read_bytes())
        shell("printf \"config interface 'lan'\\n option ipaddr '127.0.0.1'\\n\" >/etc/config/network; mkdir -p /var/run/ubus")
        docker('exec','-d',tag,'/sbin/ubusd')
        shell('sleep 1; /etc/init.d/uhttpd start; sleep 1')
        try:
            sp.run(['sudo','nsenter','--target',pid,'--net','--','python3',
                    'tests/enrollment-client.py',cert],check=True,timeout=60)
            trace=shell('cat /tmp/transitions')
            assert all(s in trace for s in (b'rpcd start',b'dropbear start',b'uhttpd restart'))
            assert shell(state).strip()==b'ready'
            assert b'session' in shell('ubus list session')
            print('HTTPS, rpcd session object and service requests passed')
        finally:
            print(shell('cat /tmp/transitions; tail -5 /tmp/test.log; true').decode(errors='replace'))
finally:
    sp.run(['docker','rm','-f',tag],check=False)
    sp.run(['docker','image','rm',tag],check=True)
