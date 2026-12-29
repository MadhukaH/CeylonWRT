# Phase 67 | Stable candidate distribution review

**HOLD** for build 52360782599 at c70b8fe9bd5ed3dc2fc62f981252c01a51c727a1.
The [ledger](STABLE_PHASE67.json) covers 44 previously pending packages.
Fifteen additional conditional payload decisions bring the total to 170 of
199. The [29 holds](STABLE_OPEN_ITEMS.csv) comprise 21 source obligations,
seven scope questions and one external determination. These categories
do not count individual third-party rights questions. No legal opinion,
maintainer signature, combined-work approval or standalone APK clearance
is implied. The actual stable gate rejected the candidate with Rights pending.

## Configuration evidence

Local review matched config.buildinfo, feeds.buildinfo and version.buildinfo
to the target checksums in the pinned baseline. The multi-profile selection
includes ramips, mt7621 and tozed_zlt-s12-pro. The empty per-device package
override does not describe the final custom ImageBuilder package list.
Keep the 199-entry manifest and project inputs. The ledger pins generic
and mt7621 kernel fragments and BusyBox defaults. These inputs do not
establish the final generated kernel or BusyBox configuration.

The uImage payload CRC and boundary matched. The nested LZMA stream starts
at image offset 5772. The decoded kernel identifies Linux 6.12.122,
OpenWrt r33553-be3d18fc70, GCC 14.3.0 and GNU ld 2.44. No IKCFG_ST marker
was found. cfg80211, compat and mac80211 show matching MIPS32_R2 vermagic.
BusyBox identifies 1.37.0. The stripped runtime libraries lack .comment.
The kernel banner cannot establish the compilation history for libgcc and
libatomic. Obtain the generated configs, selected backport patches and
[compilation evidence](https://www.gnu.org/licenses/gcc-exception-3.1.html).

CI checks the pinned firmware, decompressed kernel hash and banner,
ledger coverage, historic ROM paths, font hashes and notice digest.
The local metadata extraction and licensing assessments are separate.

## Font blockers

The two ROM files match the SDK. The local review read OpenType name
records and OS/2 fsType with FontTools. Embedding flags alone do not
establish permission to distribute the files in firmware.

- GoogleSans-Regular.woff2 is Google Sans 1.020 from 2017. Name ID 13
  explicitly describes a restricted release. The [2025 OFL release](https://github.com/google/fonts/blob/main/ofl/googlesans/OFL.txt)
  does not by itself establish rights for this exact older artifact.
- TypoGraphica.woff2 is Sharkshock version 3.00 from June 29, 2017.
  Name records refer to the [vendor terms](https://www.sharkshock.net/license.html).
  No grant covering redistribution of this artifact was supplied.

Obtain permission for both exact files or remove them from all distributed
inputs, including SDK archives, and rebuild with reviewed replacements.
A CSS override alone leaves the embedded assets. Check icon provenance and
template changes separately. No font files were changed.

## Source findings and conditions

- The [Chromium OS example](https://outflux.net/teach-seccomp/) links a
  [BSD license](https://outflux.net/teach-seccomp/LICENSE). The first 22
  lines of the [example header](https://outflux.net/teach-seccomp/step-2/seccomp-bpf.h)
  match the pinned procd header. Additional files have matching author
  and license references. The [reporter](https://outflux.net/teach-seccomp/step-3/syscall-reporter.c)
  differs from the downstream implementation. Retain the BSD terms and
  downstream notices with LGPL units and GPL recipe inputs. The small
  setlbf helper relies on package scope. No new author permission is claimed.
- Preserve musl COPYRIGHT, MIPS MIT and embedded component notices. The
  inherited toolchain label is not a substitute for musl terms.
- Preserve OpenSSL Apache terms, third-party notices and modification
  records. Only libcrypto and libssl are in that payload. libwebsockets
  uses OpenSSL and libuv. Retain the entire exception schedule. Wget's
  section 7 permission requires corresponding OpenSSL sources too.
- Preserve the GPLv3 utility sources, generated inputs, installation
  information where required and build scripts for timeout and Wget.
  These conditions remain open at product level.
- APK uses the mbedTLS backend. Keep the GPLv2 scope of original nftables
  code and choose the GPLv2 option for mini-gmp. Preserve all individual
  grants. The ledger identifies files relying on aggregate scope for
  APK, libnftnl, nftables and odhcpd. The separate odhcp6c remains open.
- Four hostapd helpers match recipe bytes. No wpad executable clearance
  follows. Retain dnsmasq source and patches, UBI helper sources,
  iniparser and CRC notices. Unmarked ubihealthd relies on aggregate scope.

The [notice supplement](STABLE_PHASE67_NOTICES.txt) travels with prior
notices and original source. Candidate source lists may include optional
units. They are not exact linker maps or proof of reproducibility.

## cgi-io

At review [issue 31846](https://github.com/openwrt/packages/issues/31846)
and [PR 31853](https://github.com/openwrt/packages/pull/31853) were open.
No new stable-specific determination was found. Keep the [static linkage
evidence](STABLE_PHASE66.json) and [historical audit](RC21_CGI_IO_AUDIT.md).
The static library includes util.c at 31cb3c89. Retain ISC and MIT notices.
Obtain author clarification or a documented determination for util.c and
util.h covering this build. RC21 permission was not transferred.
