#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Replace legacy 1990 RSA MD5 in OpenWrt package/system/mtd with libubox/md5.h.

Removes src/md5.c and src/md5.h (RSA Data Security, Inc. MD5 identification
clause) completely and switches seama.c, wrg.c, and wrgg.c to the existing
Public Domain / ISC <libubox/md5.h> already linked by mtd (-lubox).
Preserves all image formats, checksum semantics, partition layouts, and flash logic.
"""
import hashlib
from pathlib import Path
import sys


def replace_exact(path: Path, old: str, new: str) -> None:
    text = path.read_text(encoding="utf-8")
    if text.count(old) != 1:
        raise ValueError(f"Expected 1 occurrence in {path.name}, found {text.count(old)}")
    path.write_text(text.replace(old, new), encoding="utf-8", newline="\n")


def stage(mtd_pkg_dir: Path, notice_file: Path) -> None:
    src = mtd_pkg_dir / "src"
    if not src.is_dir():
        raise ValueError(f"Missing mtd src directory: {src}")

    # 1. Remove legacy RSA Data Security MD5 source and header completely
    for legacy in ("md5.c", "md5.h"):
        lp = src / legacy
        if not lp.is_file():
            raise ValueError(f"Expected legacy file missing before removal: {lp}")
        lp.unlink()

    # 2. Remove md5.o from src/Makefile (mtd already links -lubox)
    replace_exact(
        src / "Makefile",
        "obj = mtd.o jffs2.o crc32.o md5.o\n"
        "obj.seama = seama.o md5.o\n"
        "obj.wrg = wrg.o md5.o\n"
        "obj.wrgg = wrgg.o md5.o\n",
        "obj = mtd.o jffs2.o crc32.o\n"
        "obj.seama = seama.o\n"
        "obj.wrg = wrg.o\n"
        "obj.wrgg = wrgg.o\n",
    )

    # 3. Switch seama.c to <libubox/md5.h>
    replace_exact(src / "seama.c", '#include "md5.h"\n', "#include <libubox/md5.h>\n")
    replace_exact(src / "seama.c", "\tMD5_CTX ctx;\n", "\tmd5_ctx_t ctx;\n")
    replace_exact(
        src / "seama.c",
        "\tMD5_Init(&ctx);\n"
        "\tMD5_Update(&ctx, buf, data_size);\n"
        "\tMD5_Final(digest, &ctx);\n",
        "\tmd5_begin(&ctx);\n"
        "\tmd5_hash(buf, data_size, &ctx);\n"
        "\tmd5_end(digest, &ctx);\n",
    )

    # 4. Switch wrg.c to <libubox/md5.h>
    replace_exact(src / "wrg.c", '#include "md5.h"\n', "#include <libubox/md5.h>\n")
    replace_exact(src / "wrg.c", "\tMD5_CTX ctx;\n", "\tmd5_ctx_t ctx;\n")
    replace_exact(
        src / "wrg.c",
        "\tMD5_Init(&ctx);\n"
        "\tMD5_Update(&ctx, (char *)&shdr->offset, sizeof(shdr->offset));\n"
        "\tMD5_Update(&ctx, (char *)&shdr->devname, sizeof(shdr->devname));\n"
        "\tMD5_Update(&ctx, buf, data_size);\n"
        "\tMD5_Final(digest, &ctx);\n",
        "\tmd5_begin(&ctx);\n"
        "\tmd5_hash((char *)&shdr->offset, sizeof(shdr->offset), &ctx);\n"
        "\tmd5_hash((char *)&shdr->devname, sizeof(shdr->devname), &ctx);\n"
        "\tmd5_hash(buf, data_size, &ctx);\n"
        "\tmd5_end(digest, &ctx);\n",
    )

    # 5. Switch wrgg.c to <libubox/md5.h>
    replace_exact(src / "wrgg.c", '#include "md5.h"\n', "#include <libubox/md5.h>\n")
    replace_exact(src / "wrgg.c", "\tMD5_CTX ctx;\n", "\tmd5_ctx_t ctx;\n")
    replace_exact(
        src / "wrgg.c",
        "\tMD5_Init(&ctx);\n"
        "\tMD5_Update(&ctx, (char *)&shdr->offset, sizeof(shdr->offset));\n"
        "\tMD5_Update(&ctx, (char *)&shdr->dev_name, sizeof(shdr->dev_name));\n"
        "\tMD5_Update(&ctx, buf, data_size);\n"
        "\tMD5_Final(digest, &ctx);\n",
        "\tmd5_begin(&ctx);\n"
        "\tmd5_hash((char *)&shdr->offset, sizeof(shdr->offset), &ctx);\n"
        "\tmd5_hash((char *)&shdr->dev_name, sizeof(shdr->dev_name), &ctx);\n"
        "\tmd5_hash(buf, data_size, &ctx);\n"
        "\tmd5_end(digest, &ctx);\n",
    )

    # 6. Bump PKG_RELEASE 27 -> 28 and build cleanly inside SDK BUILD_DIR
    replace_exact(mtd_pkg_dir / "Makefile", "PKG_RELEASE:=27\n", "PKG_RELEASE:=28\n")
    replace_exact(
        mtd_pkg_dir / "Makefile",
        "PKG_BUILD_DIR := $(KERNEL_BUILD_DIR)/$(PKG_NAME)\n",
        "PKG_BUILD_DIR := $(BUILD_DIR)/$(PKG_NAME)\n",
    )

    # 7. Verify zero remaining RSA Data Security strings in mtd/src/
    for p in src.iterdir():
        if p.is_file():
            raw = p.read_bytes()
            if b"RSA Data Security" in raw or b"MD5_Init" in raw or b"MD5_Update" in raw:
                raise ValueError(f"Residual legacy RSA MD5 reference found in {p.name}")

    if not notice_file.is_file():
        raise ValueError(f"Missing libubox MD5 notice file: {notice_file}")
    (mtd_pkg_dir / "MD5-LIBUBOX-NOTICE.txt").write_bytes(notice_file.read_bytes())


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("Usage: stage-mtd-libubox-md5.py MTD_PACKAGE_DIR NOTICE_FILE")
    stage(Path(sys.argv[1]), Path(sys.argv[2]))
    print("Replaced legacy RSA MD5 in mtd with Public Domain/ISC <libubox/md5.h> (PKG_RELEASE:=28).")
