# SPDX-License-Identifier: GPL-2.0-only
"""Sandbox the actual CGI. Never invoke host passwd, init or UCI."""
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

root = Path(__file__).resolve().parents[1]
bash = (str(Path(shutil.which("git")).parents[1] / "bin/bash.exe")
        if os.name == "nt" else "bash")
lib = (root / "files/usr/lib/first-login.sh").read_text()
cgi = (root / "files/usr/share/first-login/cgi-bin/enroll").read_text()
with tempfile.TemporaryDirectory() as temp:
    os.chdir(temp)
    Path("lib").write_text(lib.replace("/etc/shadow", "shadow") + """
uci() { echo 192.168.2.1/24; }
save() {
    IFS= read -r a && IFS= read -r b && [ "$a" = "$b" ] || return 1
    [ -z "$FAIL" ] || return 1
    echo 'root:$6$salt$dummy:1:0:99999:7:::' >shadow
}
""", newline="\n")
    script = (cgi.replace("/usr/lib/first-login.sh", "./lib")
              .replace("/tmp/ceylon-enrollment", "session")
              .replace("/bin/passwd root", "save")
              .replace("/proc/sys/kernel/random/uuid", "uuid")
              .replace("/etc/init.d/", "./fake/").replace("sleep 2", ":"))
    assert "/bin/passwd" not in script and "/etc/init.d" not in script
    Path("cgi").write_text(script, newline="\n")
    Path("uuid").write_bytes(b"a"*36 + b"\n")
    shadow = Path("shadow")

    def request(body="", **extra):
        env = dict(os.environ, HTTPS="on", HTTP_HOST="192.168.2.1",
                   REQUEST_METHOD="POST" if body else "GET",
                   CONTENT_TYPE="application/octet-stream", CONTENT_LENGTH=str(len(body)))
        env.update(extra)
        return subprocess.run([bash, "cgi"], input=body.encode(), env=env,
                              stdout=subprocess.PIPE, check=True).stdout.split(b"\r\n\r\n")[1].decode()

    for bad in ("", "root:", "root:!:1:0:99999:7:::", "root::1:0:99999:7:::\n"*2):
        shadow.write_bytes(bad.encode())
        assert request() == "Denied"
    shadow.write_bytes(b"root::1:0:99999:7:::\n")
    token = request()
    assert token == "a"*36
    pw = "Test input !#%&\\'99"
    good = f"{token}\n{pw}\n{pw}\n"
    for bad in (good + "x", good.replace(pw, "tiny"), good.replace(pw, " "*12),
                good.replace(token, "z"*36), good.replace(pw, "x", 1), good.replace("!", "\t")):
        assert request(bad) == "Denied"
    for bad in (dict(HTTPS="off"), dict(HTTP_HOST="example.org"), dict(FAIL="1"),
                dict(CONTENT_TYPE="text/plain"), dict(CONTENT_LENGTH="168")):
        assert request(good, **bad) == "Denied"
    Path("session/lock").mkdir()
    assert request(good) == "Denied"
    Path("session/lock").rmdir()
    assert request(good) == "saved"
    assert request(good) == request() == "Denied"
    assert shadow.read_bytes().startswith(b"root:$6$")
    os.chdir(root)
print("First login CGI policy passed")
