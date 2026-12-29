# SPDX-License-Identifier: GPL-2.0-only
"""Runs in the offline network namespace using a disposable trusted certificate."""
import http.client
import ssl
import secrets
import sys
import time

ctx = ssl.create_default_context(cafile=sys.argv[1])
def get(path, body=None):
    c = http.client.HTTPSConnection('127.0.0.1', context=ctx, timeout=8)
    try:
        c.request('GET' if body is None else 'POST', path, body,
                  {'Content-Type': 'application/octet-stream'})
        r = c.getresponse()
        return r.status, r.read()
    finally:
        c.close()

assert b'Set root password' in get('/')[1]
for path in ('/cgi-bin/luci/', '/ubus'):
    assert get(path)[0] in (403,404)
url = '/cgi-bin/enroll'
code, nonce = get(url)
print('HTTPS enrollment GET',code,len(nonce), flush=True)
assert code == 200 and len(nonce)==36
pw = secrets.token_hex(16).encode()
body = b'\n'.join([nonce,pw,pw,b''])
assert get(url,body.replace(nonce,b'x'*36))[0]==403
assert get(url,body)==(200,b'saved')
assert get(url,body)[0]==403
for attempt in range(20):
    time.sleep(1)
    try:
        if get(url)[0]==404:
            code, page = get('/')
            assert code == 200 and b'URL=cgi-bin/luci/' in page
            print('TLS enrollment switched to normal web root')
            break
    except (OSError,http.client.HTTPException):
        continue
else:
    raise RuntimeError('No web transition')
