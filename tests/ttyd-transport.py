#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Loopback-only TLS and WebSocket test of the shipped MIPS executable."""
import base64
import os
from pathlib import Path
import socket
import ssl
import subprocess as sp
import tempfile
import time


def check(origin):
    ctx = ssl.create_default_context(cafile="cert.pem")
    ctx.set_alpn_protocols(["h2", "http/1.1"])
    key = base64.b64encode(os.urandom(16)).decode()
    with socket.create_connection(("127.0.0.1", 17681), timeout=10) as raw:
        with ctx.wrap_socket(raw, server_hostname="localhost") as tls:
            if tls.selected_alpn_protocol() != "http/1.1":
                raise RuntimeError("Terminal did not select HTTP/1.1")
            tls.sendall((
                "GET /ws HTTP/1.1\r\nHost: localhost:17681\r\n"
                f"Origin: {origin}\r\nUpgrade: websocket\r\nConnection: Upgrade\r\n"
                f"Sec-WebSocket-Key: {key}\r\nSec-WebSocket-Version: 13\r\n"
                "Sec-WebSocket-Protocol: tty\r\n\r\n"
            ).encode())
            return tls.makefile("rb").readline(512).split()[1:2] == [b"101"]


image, = Path("dist").glob("*.bin")
data = image.read_bytes()
with tempfile.TemporaryDirectory() as temp:
    os.chdir(temp)
    Path("root.sqfs").write_bytes(data[data.index(b"hsqs"):])
    sp.run(["unsquashfs", "-no-xattrs", "root.sqfs", "lib", "usr/lib", "usr/bin/ttyd"], check=True)
    sp.run(["openssl", "req", "-newkey", "ec", "-pkeyopt", "ec_paramgen_curve:P-256",
            "-nodes", "-x509", "-days", "1", "-subj", "/CN=localhost",
            "-addext", "subjectAltName=DNS:localhost", "-keyout", "key.pem", "-out", "cert.pem"], check=True)
    root = str(Path("squashfs-root").resolve())
    proc = sp.Popen(["qemu-mipsel", "-L", root, root + "/usr/bin/ttyd", "-i", "127.0.0.1",
                     "-p", "17681", "-S", "-C", "cert.pem", "-K", "key.pem", "-O", "/bin/false"])
    try:
        for _ in range(80):
            if proc.poll() is not None:
                raise RuntimeError("ttyd exited before TLS test")
            try:
                if not check("https://localhost:17681"):
                    raise RuntimeError("Matching origin rejected")
                break
            except ConnectionRefusedError:
                time.sleep(0.25)
        else:
            raise RuntimeError("No ttyd listener")
        try:
            if check("https://different.invalid"):
                raise RuntimeError("Different origin accepted")
        except ConnectionResetError:
            pass
        if not check("https://localhost:17681"):
            raise RuntimeError("Terminal unavailable after rejection")
        print("MIPS ttyd TLS, ALPN and WebSocket origin tests passed")
    finally:
        proc.kill()
        proc.wait()
