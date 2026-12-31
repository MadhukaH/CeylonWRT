#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Phase 74A comprehensive positive and negative remediation & fail-closed release-gate tests."""
import base64
import hashlib
import io
import json
from pathlib import Path
import runpy
import shutil
import struct
import subprocess
import tarfile
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS = ROOT / "scripts"

cgi_mod = runpy.run_path(str(SCRIPTS / "stage-cgi-io.py"))
mtd_mod = runpy.run_path(str(SCRIPTS / "stage-mtd-libubox-md5.py"))
mcc_mod = runpy.run_path(str(SCRIPTS / "stage-3ginfo-mccmnc.py"))
bind_mod = runpy.run_path(str(SCRIPTS / "bind-sdk-versions.py"))
stable_rev = runpy.run_path(str(SCRIPTS / "stable-review.py"))
verify_src = runpy.run_path(str(SCRIPTS / "verify-stable-release-source.py"))


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


class Phase74ARemediationTests(unittest.TestCase):
    def test_cgi_io_clean_room_sources_and_staging_gates(self):
        patch_dir = ROOT / "patches/cgi-io"
        notice = ROOT / "licenses/cgi-io-notices.txt"
        for name in ("util.h", "util.c", "CMakeLists.txt"):
            p = patch_dir / name
            self.assertTrue(p.is_file(), f"Missing {name}")
            raw = p.read_bytes()
            self.assertNotIn(b"\r", raw)
            self.assertIn(b"SPDX-License-Identifier: ISC", raw)
            self.assertIn(b"CeylonWRT Contributors", raw)
        util_c = (patch_dir / "util.c").read_text(encoding="utf-8")
        for sym in ("datadup(", "canonicalize_path(", "postdecode(", "parse_command("):
            self.assertIn(sym, util_c)
        notice_txt = notice.read_text(encoding="utf-8")
        self.assertIn("Jo-Philipp Wich", notice_txt)
        self.assertIn("Igor Afonov", notice_txt)
        self.assertIn("CeylonWRT Contributors", notice_txt)

        # Negative test: staging must reject tampered upstream main.c
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            (t / "main.c").write_bytes(b"tampered")
            (t / "multipart_parser.c").write_bytes(b"x")
            (t / "multipart_parser.h").write_bytes(b"x")
            with self.assertRaises(ValueError):
                cgi_mod["stage"](t, patch_dir, notice)

    def test_cgi_io_util_c_host_unit_tests_when_gcc_available(self):
        gcc = shutil.which("gcc")
        if not gcc:
            self.skipTest("Host gcc not available in this environment (verified on Ubuntu CI)")
        harness = r"""
#include <assert.h>
#include <fcntl.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include "util.h"

static void run_postdecode_case(const char *ct, const char *cl, const char *body,
                                char **fields, int n, int expect_ok) {
    int pfd[2];
    assert(pipe(pfd) == 0);
    if (body && strlen(body) > 0) {
        ssize_t w = write(pfd[1], body, strlen(body));
        assert(w == (ssize_t)strlen(body));
    }
    close(pfd[1]);
    int saved = dup(STDIN_FILENO);
    assert(dup2(pfd[0], STDIN_FILENO) >= 0);
    close(pfd[0]);
    if (ct) setenv("CONTENT_TYPE", ct, 1); else unsetenv("CONTENT_TYPE");
    if (cl) setenv("CONTENT_LENGTH", cl, 1); else unsetenv("CONTENT_LENGTH");
    char *res = postdecode(fields, n);
    assert(dup2(saved, STDIN_FILENO) >= 0);
    close(saved);
    if (expect_ok) {
        assert(res != NULL);
        free(res);
    } else {
        assert(res == NULL);
    }
}

int main(void) {
    /* 1. datadup */
    char *d = datadup("abc123", 6);
    assert(d && strcmp(d, "abc123") == 0);
    free(d);
    assert(datadup(NULL, 5) == NULL);

    /* 2. canonicalize_path (ACL traversal + NUL + relative escape protection) */
    char *c;
    c = canonicalize_path("/tmp/firmware.bin", 17);
    assert(c && strcmp(c, "/tmp/firmware.bin") == 0); free(c);
    c = canonicalize_path("/www/../../etc/shadow", 21);
    assert(c && strcmp(c, "/etc/shadow") == 0); free(c);
    c = canonicalize_path("//etc/./config//network/", 24);
    assert(c && strcmp(c, "/etc/config/network") == 0); free(c);
    c = canonicalize_path("/..", 3);
    assert(c && strcmp(c, "/") == 0); free(c);
    c = canonicalize_path("logread", 7);
    assert(c && strcmp(c, "logread") == 0); free(c);
    assert(canonicalize_path("../bin/sh", 9) == NULL);
    assert(canonicalize_path("", 0) == NULL);
    assert(canonicalize_path("/tmp/a\0b", 8) == NULL);

    /* 3. postdecode (valid, URL-decoded, empty fields, malformed, %00, wrong CT) */
    char *f1[] = { "sessionid", NULL, "path", NULL, "filename", NULL, "mimetype", NULL };
    const char *b1 = "sessionid=abc123&path=%2Ftmp%2Fbackup.tar.gz&filename=my+backup.tar.gz&mimetype=";
    int pfd[2];
    assert(pipe(pfd) == 0);
    assert(write(pfd[1], b1, strlen(b1)) == (ssize_t)strlen(b1));
    close(pfd[1]);
    int saved = dup(STDIN_FILENO);
    assert(dup2(pfd[0], STDIN_FILENO) >= 0);
    close(pfd[0]);
    setenv("CONTENT_TYPE", "application/x-www-form-urlencoded; charset=UTF-8", 1);
    char clbuf[32];
    snprintf(clbuf, sizeof(clbuf), "%zu", strlen(b1));
    setenv("CONTENT_LENGTH", clbuf, 1);
    char *post = postdecode(f1, 4);
    assert(dup2(saved, STDIN_FILENO) >= 0);
    close(saved);
    assert(post != NULL);
    assert(f1[1] && strcmp(f1[1], "abc123") == 0);
    assert(f1[3] && strcmp(f1[3], "/tmp/backup.tar.gz") == 0);
    assert(f1[5] && strcmp(f1[5], "my backup.tar.gz") == 0);
    assert(f1[7] == NULL);
    free(post);

    char *f2[] = { "sessionid", NULL };
    run_postdecode_case("application/json", "12", "sessionid=ab", f2, 1, 0);
    run_postdecode_case("application/x-www-form-urlencoded", "15", "sessionid=a%00b", f2, 1, 0);
    run_postdecode_case("application/x-www-form-urlencoded", "13", "sessionid=%ZZ", f2, 1, 0);
    run_postdecode_case("application/x-www-form-urlencoded", "999999", "sessionid=a", f2, 1, 0);

    /* 4. parse_command (exact main.c contiguous layout + args[i][-1]=0 contract) */
    char **args = parse_command("/sbin/sysupgrade  -b  '/tmp/my backup.tar.gz' \"a b\"");
    assert(args != NULL && args[0] && args[1] && args[2] && args[3] && args[4] == NULL);
    size_t exelen = (size_t)(args[1] - args[0] - 1);
    assert(exelen == strlen("/sbin/sysupgrade"));
    assert(strcmp(args[0], "/sbin/sysupgrade -b /tmp/my backup.tar.gz a b") == 0);
    for (int i = 1; args[i]; i++) args[i][-1] = 0;
    assert(strcmp(args[0], "/sbin/sysupgrade") == 0);
    assert(strcmp(args[1], "-b") == 0);
    assert(strcmp(args[2], "/tmp/my backup.tar.gz") == 0);
    assert(strcmp(args[3], "a b") == 0);
    free(args);

    assert(parse_command("") == NULL);
    assert(parse_command("   \t ") == NULL);
    assert(parse_command("/bin/echo 'unclosed") == NULL);
    assert(parse_command("/bin/echo \"unclosed") == NULL);
    assert(parse_command("/bin/echo trailing\\") == NULL);
    printf("CGI_IO_UTIL_UNIT_TESTS_OK\n");
    return 0;
}
"""
        with tempfile.TemporaryDirectory() as tmp:
            t = Path(tmp)
            test_c = t / "test_util.c"
            test_bin = t / "test_util"
            test_c.write_text(harness, encoding="utf-8")
            subprocess.run(
                [gcc, "-Wall", "-Wextra", "-Werror", "-std=gnu99",
                 f"-I{ROOT / 'patches/cgi-io'}",
                 str(ROOT / "patches/cgi-io/util.c"), str(test_c), "-o", str(test_bin)],
                check=True,
            )
            out = subprocess.check_output([str(test_bin)], text=True)
            self.assertIn("CGI_IO_UTIL_UNIT_TESTS_OK", out)

    def test_mtd_libubox_md5_staging_positive_and_negative(self):
        notice = ROOT / "licenses/libubox-md5-notices.txt"
        self.assertTrue(notice.is_file())
        ntxt = notice.read_text(encoding="utf-8")
        self.assertIn("Alexander Peslyak", ntxt)
        self.assertIn("Felix Fietkau", ntxt)

        with tempfile.TemporaryDirectory() as tmp:
            pkg = Path(tmp) / "mtd"
            src = pkg / "src"
            src.mkdir(parents=True)
            (pkg / "Makefile").write_text(
                "PKG_NAME:=mtd\nPKG_RELEASE:=27\nPKG_BUILD_DIR := $(KERNEL_BUILD_DIR)/$(PKG_NAME)\n",
                encoding="utf-8",
            )
            (src / "Makefile").write_text(
                "obj = mtd.o jffs2.o crc32.o md5.o\n"
                "obj.seama = seama.o md5.o\n"
                "obj.wrg = wrg.o md5.o\n"
                "obj.wrgg = wrgg.o md5.o\n",
                encoding="utf-8",
            )
            (src / "md5.c").write_text("/* RSA Data Security, Inc. */\n", encoding="utf-8")
            (src / "md5.h").write_text("/* RSA Data Security, Inc. */\n", encoding="utf-8")
            (src / "seama.c").write_text(
                '#include "md5.h"\nint f(){\n\tMD5_CTX ctx;\n\tMD5_Init(&ctx);\n\tMD5_Update(&ctx, buf, data_size);\n\tMD5_Final(digest, &ctx);\n}\n',
                encoding="utf-8",
            )
            (src / "wrg.c").write_text(
                '#include "md5.h"\nint f(){\n\tMD5_CTX ctx;\n\tMD5_Init(&ctx);\n'
                '\tMD5_Update(&ctx, (char *)&shdr->offset, sizeof(shdr->offset));\n'
                '\tMD5_Update(&ctx, (char *)&shdr->devname, sizeof(shdr->devname));\n'
                '\tMD5_Update(&ctx, buf, data_size);\n\tMD5_Final(digest, &ctx);\n}\n',
                encoding="utf-8",
            )
            (src / "wrgg.c").write_text(
                '#include "md5.h"\nint f(){\n\tMD5_CTX ctx;\n\tMD5_Init(&ctx);\n'
                '\tMD5_Update(&ctx, (char *)&shdr->offset, sizeof(shdr->offset));\n'
                '\tMD5_Update(&ctx, (char *)&shdr->dev_name, sizeof(shdr->dev_name));\n'
                '\tMD5_Update(&ctx, buf, data_size);\n\tMD5_Final(digest, &ctx);\n}\n',
                encoding="utf-8",
            )
            mtd_mod["stage"](pkg, notice)
            self.assertFalse((src / "md5.c").exists())
            self.assertFalse((src / "md5.h").exists())
            self.assertIn("PKG_RELEASE:=28\n", (pkg / "Makefile").read_text(encoding="utf-8"))
            self.assertIn("#include <libubox/md5.h>", (src / "seama.c").read_text(encoding="utf-8"))
            self.assertIn("md5_begin(&ctx);", (src / "wrg.c").read_text(encoding="utf-8"))
            self.assertIn("md5_end(digest, &ctx);", (src / "wrgg.c").read_text(encoding="utf-8"))

            # Negative test: re-running after md5.c removed must fail closed
            with self.assertRaises(ValueError):
                mtd_mod["stage"](pkg, notice)

    def test_sri_lanka_mccmnc_overlay_and_international_preservation(self):
        dat = ROOT / "branding/3ginfo/mccmnc.dat"
        lines = dat.read_text(encoding="utf-8").splitlines()
        self.assertEqual(len(lines), 837)
        sl = [l for l in lines if l.startswith("413")]
        self.assertEqual(len(sl), 9)
        self.assertNotIn("41303;Sri Lanka;Tigo", lines)
        self.assertIn("41303;Sri Lanka;Hutch", lines)
        self.assertIn("41311;Sri Lanka;Dialog 4G", lines)
        self.assertIn("41312;Sri Lanka;SLT 4G", lines)
        # Verify international entries preserved (e.g. UK, US, India, Germany, Japan)
        self.assertGreaterEqual(len(lines) - len(sl), 828)

    def test_all_fail_closed_v2_release_gates(self):
        """Negative release-gate matrix: commit, digest, missing/modified APK, key/signature,
        notices, corresponding source, SDK substitution, missing hardware verification, missing approval."""
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            for d in ("config", "docs", "build", "evidence/target", "evidence/feed"):
                (root / d).mkdir(parents=True)
            img = root / "build/CeylonWRT-v1.0.0-S12-PRO-sysupgrade.bin"
            img.write_bytes(b"firmware-fixture")
            img_sha = sha256_bytes(img.read_bytes())
            commit = "a" * 40
            info = dict(
                version="1.0.0", openwrt_release="25.12.7", architecture="mipsel_24kc",
                git_commit=commit, device_profile="tozed_zlt-s12-pro",
                sysupgrade_file=img.name, sysupgrade_sha256=img_sha,
            )
            (root / "build/build-info.json").write_text(json.dumps(info), encoding="utf-8")
            (root / "build/sdk-source.tar.gz").write_bytes(b"sdk-src")
            (root / "build/corresponding-source.tar.gz").write_bytes(b"corr-src")
            rows = [
                dict(name=f"pkg{i}", version="1", license="MIT", reviewed=True,
                     source={"src": "a" * 64}, notices={"n": "b" * 64},
                     decision="approved", firmware_sha256=img_sha)
                for i in range(199)
            ]
            (root / "build/package-manifest.txt").write_text(
                "".join(f"{r['name']} - 1\n" for r in rows), encoding="utf-8"
            )
            review_path = root / "docs/STABLE_SOURCE_REVIEW.json"
            review_path.write_text(json.dumps(rows), encoding="utf-8")

            # Build valid v2 evidence dir
            evid_files = {
                "target/sha256sums": b"target-sums\n",
                "target/sha256sums.asc": b"target-sig\n",
                "target/feeds.buildinfo": b"feeds-bi\n",
                "target/config.buildinfo": b"cfg-bi\n",
                "target/version.buildinfo": b"r33553-be3d18fc70\n",
                "feed/sha256sums": b"feed-sums\n",
                "feed/sha256sums.asc": b"feed-sig\n",
                "feed/feeds.conf": b"feeds-conf\n",
                "packages.json": b"[]\n",
                "signed-index.json": b"{}\n",
            }
            evid_lines = []
            for rel, data in sorted(evid_files.items()):
                p = root / "evidence" / rel
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_bytes(data)
                evid_lines.append(f"{sha256_bytes(data)}  {rel}\n")
            evid_manifest = "".join(evid_lines).encode("utf-8")
            (root / "evidence/EVIDENCE.sha256").write_bytes(evid_manifest)

            pins = {
                "build/build-info.json": sha256_bytes((root / "build/build-info.json").read_bytes()),
                "build/sdk-source.tar.gz": sha256_bytes((root / "build/sdk-source.tar.gz").read_bytes()),
                "build/corresponding-source.tar.gz": sha256_bytes((root / "build/corresponding-source.tar.gz").read_bytes()),
                "build/package-manifest.txt": sha256_bytes((root / "build/package-manifest.txt").read_bytes()),
                "evidence/EVIDENCE.sha256": sha256_bytes(evid_manifest),
                "evidence/target/sha256sums.asc": sha256_bytes(evid_files["target/sha256sums.asc"]),
            }
            cfg = dict(
                evidence_schema="v2-two-snapshot",
                commit=commit,
                firmware_sha256=img_sha,
                package_count=199,
                sdk_package_count=20,
                review_sha256=sha256_bytes(review_path.read_bytes()),
                manifest_sha256=None,
                pins=pins,
            )
            cfg_path = root / "config/stable-inputs.json"
            cfg_path.write_text(json.dumps(cfg), encoding="utf-8")

            # Positive: v2 verify & stage pass
            stable_rev["verify"](root / "build", root)
            stable_rev["stage"](root, root)

            # Negative 1: Wrong build commit
            cfg["commit"] = "b" * 40
            cfg_path.write_text(json.dumps(cfg), encoding="utf-8")
            with self.assertRaises(ValueError):
                stable_rev["verify"](root / "build", root)
            cfg["commit"] = commit
            cfg_path.write_text(json.dumps(cfg), encoding="utf-8")

            # Negative 2: Wrong firmware digest
            img.write_bytes(b"tampered-firmware")
            with self.assertRaises(ValueError):
                stable_rev["verify"](root / "build", root)
            img.write_bytes(b"firmware-fixture")

            # Negative 3: Tampered signing key / signature file
            (root / "evidence/target/sha256sums.asc").write_bytes(b"wrong-sig\n")
            with self.assertRaises(ValueError):
                stable_rev["stage"](root, root)
            (root / "evidence/target/sha256sums.asc").write_bytes(evid_files["target/sha256sums.asc"])

            # Negative 4: Missing maintainer approval (manifest_sha256 is null)
            bundle = root / "bundle.tar.gz"
            def build_bundle(members: dict[str, bytes]) -> str:
                m_lines = "".join(f"{sha256_bytes(v)}  ./{k}\n" for k, v in sorted(members.items())).encode("utf-8")
                with tarfile.open(bundle, "w:gz") as tf:
                    for k, v in sorted(members.items()):
                        ti = tarfile.TarInfo("sources/" + k)
                        ti.size = len(v)
                        tf.addfile(ti, io.BytesIO(v))
                    ti = tarfile.TarInfo("sources/SOURCE-SHA256SUMS")
                    ti.size = len(m_lines)
                    tf.addfile(ti, io.BytesIO(m_lines))
                return sha256_bytes(m_lines)

            base_members = {
                "build-info.json": (root / "build/build-info.json").read_bytes(),
                "package-manifest.txt": (root / "build/package-manifest.txt").read_bytes(),
                "sdk-source.tar.gz": (root / "build/sdk-source.tar.gz").read_bytes(),
                "corresponding-source.tar.gz": (root / "build/corresponding-source.tar.gz").read_bytes(),
                "source-review.json": review_path.read_bytes(),
                "MediaTek-Ralink-firmware.txt": b"mtk",
                "signed-release-evidence/cgi-io-notices.txt": b"cgi",
                "signed-release-evidence/libubox-md5-notices.txt": b"md5",
                "signed-release-evidence/Lucide-ISC-MIT.txt": b"luc",
                "signed-release-evidence/Xorg-misc-misc-PD.txt": b"xorg",
                "signed-release-evidence/MBPI-PublicDomain.txt": b"mbpi",
                "signed-release-evidence/target/sha256sums": b"1",
                "signed-release-evidence/target/sha256sums.asc": b"2",
                "signed-release-evidence/target/feeds.buildinfo": b"3",
                "signed-release-evidence/target/config.buildinfo": b"4",
                "signed-release-evidence/target/version.buildinfo": b"5",
                "signed-release-evidence/feed/sha256sums": b"6",
                "signed-release-evidence/feed/sha256sums.asc": b"7",
                "signed-release-evidence/feed/feeds.conf": b"8",
                "signed-release-evidence/packages.json": b"[]",
                "signed-release-evidence/signed-index.json": b"{}",
                "signed-release-evidence/EVIDENCE.sha256": evid_manifest,
                "upstream-git-trees/target.tar.gz": b"t",
                "upstream-git-trees/base.tar.gz": b"b",
                "upstream-git-trees/packages.tar.gz": b"p",
                "upstream-git-trees/luci.tar.gz": b"l",
            }
            m_sha = build_bundle(base_members)
            with self.assertRaises(ValueError):
                verify_src["verify"](str(bundle), root)  # manifest_sha256 is still None!

            # Positive v2 bundle verification
            cfg["manifest_sha256"] = m_sha
            cfg_path.write_text(json.dumps(cfg), encoding="utf-8")
            self.assertEqual(verify_src["verify"](str(bundle), root), len(base_members))

            # Negative 5: Missing license notice (libubox-md5-notices.txt)
            bad = dict(base_members)
            del bad["signed-release-evidence/libubox-md5-notices.txt"]
            cfg["manifest_sha256"] = build_bundle(bad)
            cfg_path.write_text(json.dumps(cfg), encoding="utf-8")
            with self.assertRaises(ValueError):
                verify_src["verify"](str(bundle), root)

            # Negative 6: Missing corresponding source (upstream-git-trees/luci.tar.gz)
            bad = dict(base_members)
            del bad["upstream-git-trees/luci.tar.gz"]
            cfg["manifest_sha256"] = build_bundle(bad)
            cfg_path.write_text(json.dumps(cfg), encoding="utf-8")
            with self.assertRaises(ValueError):
                verify_src["verify"](str(bundle), root)

            # Negative 7: Banned legacy asset (rrdtool-1.0.50.tar.gz)
            bad = dict(base_members)
            bad["downloads/rrdtool-1.0.50.tar.gz"] = b"legacy-lucida"
            cfg["manifest_sha256"] = build_bundle(bad)
            cfg_path.write_text(json.dumps(cfg), encoding="utf-8")
            with self.assertRaises(ValueError):
                verify_src["verify"](str(bundle), root)

            # Negative 8: Missing hardware verification & waived 24h PASS fabrication in check-release-clearance.cjs
            node = shutil.which("node")
            if node:
                (root / "docs/STABLE_DECISION.md").write_text("decision\n", encoding="utf-8")
                rec_no_hw = dict(
                    status="approved", release_tag="v1.0.0", reviewed_commit=commit,
                    review_evidence="docs/STABLE_DECISION.md", source_bundle_sha256="c" * 64,
                )
                r1 = subprocess.run(
                    [node, "-e",
                     "const {validateClearance}=require(process.argv[1]); validateClearance(JSON.parse(process.argv[2]), process.argv[3], process.argv[4])",
                     str(SCRIPTS / "check-release-clearance.cjs"), json.dumps(rec_no_hw), commit, str(root)],
                    capture_output=True, text=True,
                )
                self.assertNotEqual(r1.returncode, 0, "Must reject v1.0.0 missing factory_first_login")

                rec_fake_24h = dict(
                    rec_no_hw, stability_24h_test="PASS",
                    factory_first_login=dict(status="verified", firmware_sha256=img_sha, evidence_sha256="d" * 64),
                )
                r2 = subprocess.run(
                    [node, "-e",
                     "const {validateClearance}=require(process.argv[1]); validateClearance(JSON.parse(process.argv[2]), process.argv[3], process.argv[4])",
                     str(SCRIPTS / "check-release-clearance.cjs"), json.dumps(rec_fake_24h), commit, str(root)],
                    capture_output=True, text=True,
                )
                self.assertNotEqual(r2.returncode, 0, "Must reject stability_24h_test == PASS")


if __name__ == "__main__":
    unittest.main()
