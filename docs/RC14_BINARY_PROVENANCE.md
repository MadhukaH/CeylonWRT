# RC14 binary provenance review

The [machine-readable evidence](RC14_BINARY_PROVENANCE.json) applies to the
RC14 image with SHA-256 `d43ee372459370a52422fb460ff55d74bb480eb78252047434d53d7ff58942a8`.
The [build run](https://github.com/MadhukaH/CeylonWRT/actions/runs/50236049289)
used commit `9516fe0fe6742cf1c84a41c23bcca853cd695d3c`.
The firmware and SDK artifact ZIP hashes match the digests printed in the
corresponding GitHub Actions logs. The SDK files also match their SHA256SUMS.

## Method and results

The installed APK database was read directly from the image's SquashFS. Each
installed package's 160-bit identity was compared with the first 160 bits of
its full APKv3 metadata SHA-256. OpenWrt index signatures were verified using
the public key from the SHA-256-pinned
[OpenWrt keyring recipe](https://github.com/openwrt/openwrt/blob/981c978eff636fc7d81f0ed17b00e2a6317c949a/package/system/openwrt-keyring/Makefile).
That key also matched the image's key. The signed index supplied the full
metadata digest, which was checked against each downloaded APK. The five
index snapshots and their hashes are recorded in the JSON. These were fetched
at review time and may have changed since the original build.

| Check | Result |
| --- | --- |
| Installed package identities | 199 of 199 matched |
| OpenWrt signed index | 184 packages |
| GitHub SDK artifact | 15 packages |
| Regular file hashes | 1,706 matched |
| Symlink targets | 186 matched |
| Replayed project overlays | 11 matched after applying the pinned project patches and branding |
| Account database differences | 3 files contained the expected added service accounts and group membership |
| Alternative symlink | 1 `flock` link matched the util-linux alternative |
| Missing or unclassified entries | 0 |

The service accounts `dnsmasq`, `logd`, `ntp` and `ubus` have the UID/GID
values in the pinned OpenWrt recipes. Existing account records were unchanged
except for the `network` group membership. Added shadow fields contained the
`x` placeholder. The `flock` link points to `/usr/bin/util-linux-flock`, as
specified by the OpenWrt util-linux recipe. Project overlay files were
reconstructed from the SDK packages and the RC14 project patches and compared
byte for byte. File counts refer to package entries, excluding unowned files.

## Limits

The official signed indexes authenticate package metadata and file hashes.
Their `repo-commit` fields were absent. Matching these binaries does not prove
the exact source commit or reproducibility of the OpenWrt build. The SDK
artifact links the other 15 packages to the RC14 build run, although some SDK
feeds were updated during that build. The [source inventory](RC14_LICENSE_INVENTORY.md)
therefore remains a set of candidate source references where exact build
inputs cannot be established. The audit does not establish full license
compliance or cover files outside package ownership. Release clearance remains
pending.
