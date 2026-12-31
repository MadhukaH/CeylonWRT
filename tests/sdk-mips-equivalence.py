#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Isolated MIPS (qemu-mipsel) equivalence tests compiled with the OpenWrt SDK toolchain.

Tests:
1. CeylonWRT clean-room ISC patches/cgi-io/util.c compiled for mipsel_24kc_musl
   (datadup, canonicalize_path, postdecode, parse_command + main.c layout contract).
2. Patched mtd seama_fix_md5, wrg_fix_md5, wrgg_fix_md5 linked against the actual
   OpenWrt 25.12.7 MIPS libubox.so (<libubox/md5.h>), verifying bit-for-bit identical
   16-byte MD5 digests against RFC 1321 reference vectors (Python hashlib.md5) on
   offline SEAMA, WRG, and WRGG03 binary fixtures.
"""
import hashlib
from pathlib import Path
import struct
import subprocess as sp
import tempfile

ROOT = Path(__file__).resolve().parents[1]
SDK = ROOT / "build/sdk"


def find_sdk_paths():
    gcc = next(SDK.glob("staging_dir/toolchain-*/bin/mipsel-openwrt-linux-musl-gcc"))
    tc_root = gcc.parents[1]
    target_stage = next(SDK.glob("staging_dir/target-mipsel_24kc_musl"))
    return gcc, tc_root, target_stage


def run_mips(tc_root: Path, target_stage: Path, binary: Path, args=()):
    lib_dirs = f"{tc_root / 'lib'}:{target_stage / 'usr/lib'}"
    return sp.run(
        ["qemu-mipsel", "-L", str(tc_root), "-E", f"LD_LIBRARY_PATH={lib_dirs}", str(binary), *args],
        check=True,
        capture_output=True,
        text=True,
        timeout=30,
    )


def test_cgi_io_util_mips(gcc: Path, tc_root: Path, target_stage: Path) -> None:
    harness = r"""
#include <assert.h>
#include <fcntl.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include "util.h"

int main(void) {
    char *d = datadup("session-1234", 12);
    assert(d && strcmp(d, "session-1234") == 0);
    free(d);
    assert(datadup(NULL, 4) == NULL);

    char *c;
    c = canonicalize_path("/tmp/foo/../firmware.bin", 24);
    assert(c && strcmp(c, "/tmp/firmware.bin") == 0); free(c);
    c = canonicalize_path("/www/../../etc/shadow", 21);
    assert(c && strcmp(c, "/etc/shadow") == 0); free(c);
    c = canonicalize_path("logread", 7);
    assert(c && strcmp(c, "logread") == 0); free(c);
    assert(canonicalize_path("../sbin/sysupgrade", 18) == NULL);
    assert(canonicalize_path("/tmp/a\0b", 8) == NULL);

    /* postdecode */
    char *fields[] = { "sessionid", NULL, "path", NULL, "filename", NULL, "mimetype", NULL };
    const char *body = "sessionid=deadbeef&path=%2Ftmp%2Ftest.bin&filename=a+b.bin&mimetype=";
    int pfd[2];
    assert(pipe(pfd) == 0);
    assert(write(pfd[1], body, strlen(body)) == (ssize_t)strlen(body));
    close(pfd[1]);
    int saved = dup(STDIN_FILENO);
    assert(dup2(pfd[0], STDIN_FILENO) >= 0);
    close(pfd[0]);
    setenv("CONTENT_TYPE", "application/x-www-form-urlencoded", 1);
    char cl[32];
    snprintf(cl, sizeof(cl), "%zu", strlen(body));
    setenv("CONTENT_LENGTH", cl, 1);
    char *post = postdecode(fields, 4);
    assert(dup2(saved, STDIN_FILENO) >= 0);
    close(saved);
    assert(post != NULL);
    assert(fields[1] && strcmp(fields[1], "deadbeef") == 0);
    assert(fields[3] && strcmp(fields[3], "/tmp/test.bin") == 0);
    assert(fields[5] && strcmp(fields[5], "a b.bin") == 0);
    assert(fields[7] == NULL);
    free(post);

    /* parse_command exact main.c contract */
    char **args = parse_command("/sbin/sysupgrade -b '/tmp/my backup.tar.gz' \"v1\"");
    assert(args && args[0] && args[1] && args[2] && args[3] && !args[4]);
    size_t exelen = (size_t)(args[1] - args[0] - 1);
    assert(exelen == strlen("/sbin/sysupgrade"));
    assert(strcmp(args[0], "/sbin/sysupgrade -b /tmp/my backup.tar.gz v1") == 0);
    for (int i = 1; args[i]; i++) args[i][-1] = 0;
    assert(strcmp(args[0], "/sbin/sysupgrade") == 0);
    assert(strcmp(args[1], "-b") == 0);
    assert(strcmp(args[2], "/tmp/my backup.tar.gz") == 0);
    assert(strcmp(args[3], "v1") == 0);
    free(args);

    assert(parse_command("/bin/echo 'unterminated") == NULL);
    assert(parse_command("") == NULL);
    printf("MIPS_CGI_IO_UTIL_EQUIVALENCE_PASS\n");
    return 0;
}
"""
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        c_file = t / "test_cgi_util.c"
        bin_file = t / "test_cgi_util"
        c_file.write_text(harness, encoding="utf-8")
        sp.run(
            [str(gcc), "-Wall", "-Wextra", "-Werror", "-std=gnu99",
             f"-I{ROOT / 'patches/cgi-io'}",
             str(ROOT / "patches/cgi-io/util.c"), str(c_file), "-o", str(bin_file)],
            check=True,
        )
        res = run_mips(tc_root, target_stage, bin_file)
        assert "MIPS_CGI_IO_UTIL_EQUIVALENCE_PASS" in res.stdout, res.stdout
        print(res.stdout.strip())


def test_mtd_libubox_md5_mips(gcc: Path, tc_root: Path, target_stage: Path) -> None:
    mtd_src = SDK / "package/mtd/src"
    assert mtd_src.is_dir(), f"Missing patched mtd source at {mtd_src}"
    assert not (mtd_src / "md5.c").exists() and not (mtd_src / "md5.h").exists()

    # Build offline binary fixtures & expected RFC 1321 MD5 digests via Python hashlib.md5
    payload = bytes((i * 37 + 13) & 0xFF for i in range(4096))
    seama_md5 = hashlib.md5(payload).digest()

    wrg_offset = 0x00010000
    wrg_devname = b"/dev/mtdblock/1".ljust(32, b"\x00")
    wrg_md5 = hashlib.md5(struct.pack("<I", wrg_offset) + wrg_devname + payload).digest()

    wrgg_offset = 0x00020000
    wrgg_devname = b"/dev/mtdblock/2".ljust(32, b"\x00")
    wrgg_md5 = hashlib.md5(struct.pack("<I", wrgg_offset) + wrgg_devname + payload).digest()

    # Also test RFC 1321 classic vectors via libubox md5_begin/md5_hash/md5_end directly
    rfc_vec_abc = hashlib.md5(b"abc").hexdigest()
    rfc_vec_empty = hashlib.md5(b"").hexdigest()

    harness = r"""
#include <arpa/inet.h>
#include <assert.h>
#include <fcntl.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <unistd.h>
#include <libubox/md5.h>
#include "mtd.h"
#include "seama.h"
#include "wrgg.h"

int quiet = 2;
int mtdsize = 0;
int erasesize = 0;
int mtd_check_open(const char *mtd, bool write_mode) { (void)mtd; (void)write_mode; return -1; }
int mtd_erase_block(int fd, int offset) { (void)fd; (void)offset; return -1; }

struct wrg_header {
    char     signature[32];
    uint32_t magic1;
    uint32_t magic2;
    uint32_t size;
    uint32_t offset;
    char     devname[32];
    char     digest[16];
} __attribute__ ((packed));

int seama_fix_md5(struct seama_entity_header *shdr, int fd, size_t data_offset, size_t data_size);
int wrg_fix_md5(struct wrg_header *shdr, int fd, size_t data_offset, size_t data_size);
int wrgg_fix_md5(struct wrgg03_header *shdr, int fd, size_t data_offset, size_t data_size);

static void print_hex(const unsigned char *buf, size_t n) {
    for (size_t i = 0; i < n; i++) printf("%02x", buf[i]);
}

int main(int argc, char **argv) {
    assert(argc == 2);
    int fd = open(argv[1], O_RDONLY);
    assert(fd >= 0);

    /* 1. RFC 1321 empty & "abc" via shipped MIPS libubox.so */
    md5_ctx_t ctx;
    unsigned char d[16];
    md5_begin(&ctx); md5_end(d, &ctx);
    printf("RFC_EMPTY="); print_hex(d, 16); printf("\n");
    md5_begin(&ctx); md5_hash("abc", 3, &ctx); md5_end(d, &ctx);
    printf("RFC_ABC="); print_hex(d, 16); printf("\n");

    /* 2. SEAMA seama_fix_md5 + idempotent second-pass check */
    struct seama_entity_header shdr;
    memset(&shdr, 0, sizeof(shdr));
    shdr.magic = htonl(SEAMA_MAGIC);
    assert(seama_fix_md5(&shdr, fd, 0, 4096) == 0);
    assert(ntohl(shdr.size) == 4096);
    printf("SEAMA="); print_hex(shdr.md5, 16); printf("\n");
    assert(seama_fix_md5(&shdr, fd, 0, 4096) == -1); /* already fixed */

    /* 3. WRG wrg_fix_md5 + idempotent second-pass check */
    struct wrg_header whdr;
    memset(&whdr, 0, sizeof(whdr));
    whdr.offset = 0x00010000;
    memcpy(whdr.devname, "/dev/mtdblock/1", 15);
    assert(wrg_fix_md5(&whdr, fd, 0, 4096) == 0);
    assert(whdr.size == 4096);
    printf("WRG="); print_hex((const unsigned char *)whdr.digest, 16); printf("\n");
    assert(wrg_fix_md5(&whdr, fd, 0, 4096) == -1);

    /* 4. WRGG03 wrgg_fix_md5 + idempotent second-pass check */
    struct wrgg03_header ghd;
    memset(&ghd, 0, sizeof(ghd));
    ghd.offset = 0x00020000;
    memcpy(ghd.dev_name, "/dev/mtdblock/2", 15);
    assert(wrgg_fix_md5(&ghd, fd, 0, 4096) == 0);
    assert(ghd.size == 4096);
    printf("WRGG="); print_hex((const unsigned char *)ghd.digest, 16); printf("\n");
    assert(wrgg_fix_md5(&ghd, fd, 0, 4096) == -1);

    close(fd);
    return 0;
}
"""
    with tempfile.TemporaryDirectory() as tmp:
        t = Path(tmp)
        payload_file = t / "payload.bin"
        payload_file.write_bytes(payload)
        c_file = t / "test_mtd_md5.c"
        bin_file = t / "test_mtd_md5"
        c_file.write_text(harness, encoding="utf-8")
        sp.run(
            [str(gcc), "-Wall", "-std=gnu99",
             f"-I{mtd_src}", f"-I{target_stage / 'usr/include'}",
             str(mtd_src / "seama.c"), str(mtd_src / "wrg.c"), str(mtd_src / "wrgg.c"),
             str(c_file), f"-L{target_stage / 'usr/lib'}", "-lubox", "-o", str(bin_file)],
            check=True,
        )
        res = run_mips(tc_root, target_stage, bin_file, [str(payload_file)])
        kv = dict(line.split("=", 1) for line in res.stdout.splitlines() if "=" in line)
        assert kv["RFC_EMPTY"] == rfc_vec_empty, (kv["RFC_EMPTY"], rfc_vec_empty)
        assert kv["RFC_ABC"] == rfc_vec_abc, (kv["RFC_ABC"], rfc_vec_abc)
        assert kv["SEAMA"] == seama_md5.hex(), (kv["SEAMA"], seama_md5.hex())
        assert kv["WRG"] == wrg_md5.hex(), (kv["WRG"], wrg_md5.hex())
        assert kv["WRGG"] == wrgg_md5.hex(), (kv["WRGG"], wrgg_md5.hex())
        print(f"MIPS_MTD_LIBUBOX_MD5_EQUIVALENCE_PASS (SEAMA={kv['SEAMA']}, WRG={kv['WRG']}, WRGG={kv['WRGG']})")


def main() -> None:
    gcc, tc_root, target_stage = find_sdk_paths()
    test_cgi_io_util_mips(gcc, tc_root, target_stage)
    test_mtd_libubox_md5_mips(gcc, tc_root, target_stage)


if __name__ == "__main__":
    main()
