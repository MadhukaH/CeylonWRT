"""Recover the target configuration from a checksum-pinned sibling module."""
import hashlib
from pathlib import Path
import sys
import zlib

INDEX = "b75b2d5562e69740abadc5c4d105cdd565aad7e1e366bd87b9ee20cffaee5e47"
CONFIG = "b3c760784eb4bf5ef6487174d176b3b0b13cababbc031900458adea710a3e27d"
ABI = "056a353a2942e6b1168b526f60e3c1e1"
PACKAGE = f"kmods/6.12.122-1-{ABI}/kmod-ikconfig-6.12.122-r1.apk"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def recover(index, apk):
    if digest(index) != INDEX:
        raise ValueError("Unexpected target index")
    if f"{digest(apk)} *{PACKAGE}" not in index.decode().splitlines() or not apk.startswith(b"ADBd"):
        raise ValueError("Unexpected module")
    data = zlib.decompress(apk[4:], -15)
    if data.count(b"IKCFG_ST") != 1 or data.count(b"IKCFG_ED") != 1:
        raise ValueError("Ambiguous configuration")
    config = zlib.decompress(data.split(b"IKCFG_ST")[1].split(b"IKCFG_ED")[0], 31)
    if digest(config) != CONFIG:
        raise ValueError("Configuration mismatch")
    return config


if __name__ == "__main__":
    index, apk, destination = map(Path, sys.argv[1:])
    destination.write_bytes(recover(index.read_bytes(), apk.read_bytes()))
