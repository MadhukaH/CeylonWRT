# Phase 66 | Stable source reconstruction

**HOLD** for stable candidate build 52360782599,
commit c70b8fe9bd5ed3dc2fc62f981252c01a51c727a1. The [ledger](STABLE_PHASE66.json)
covers the previous 61 holds, including cgi-io. Seventeen additional conditional
payload decisions bring the total to 155 of 199. The [open list](STABLE_OPEN_ITEMS.csv)
has 34 source obligations, nine scope reviews and one external determination.
These are engineering categories. Third-party rights questions also occur
in the scope reviews. No distribution approval is implied.

## Reconstruction

The 61 records reference 38 distinct download archives plus recipe, SDK
or project inputs. The private index maps 254,822 regular file paths within
those archives to SHA-256 digests. It excludes links and metadata. Preserve
the original archives. To reproduce with Python 3.12 and zstandard, run
'python scripts/index-phase66-sources.py PATH_TO_BASELINE NEW_PRIVATE_INDEX'
outside the publication pipeline. The output path must not already exist.
CI checks the ledger, notice pins, historical decisions and ROM digests.
The local index scan is separate. Matching bytes do not prove authorship,
reproducibility of compiled objects or complete corresponding source.

Using the pinned project inputs, replay the following in an isolated directory.

- Apply comgt-ncm patch 001 to files/ncm.sh and modemband patch 001 to
  the SDK menu JSON. Apply 3ginfo patches 001 and 003 to the SDK shell
  script. Use LF and git apply with core.autocrlf=false and --unidiff-zero.
  All three results matched ROM hashes. The separate 3gdetail.js adaptation
  and third-party MCC/MNC data still need review.
- Replay scripts/stage-first-login.py with the pinned Dropbear, rpcd and
  uHTTPd originals. The three modified init files matched. Keep these
  original inputs with the project scripts and record the changes. The ttyd
  init file also matched its project overlay. Client asset questions remain.
- The OpenWrt flock alternative at priority 200 accounts for the BusyBox
  path difference. The generated applet configuration remains unverified.
- The ramips 860 patch supplies the EIP93 driver. Three integrated Linux
  module packages use the kernel-wide GPLv2 route, with each unmarked
  translation unit listed in the ledger. Preserve the complete kernel
  inputs and applied configuration. The kernel package is still pending.
- Preserve the [additional notices](STABLE_PHASE66_NOTICES.txt) including
  Dropbear and bundled libraries, Libltdl exceptions, PCRE2 LICENCE.md
  and SLJIT. Keep previous notices and original SDK files. No standalone
  APK or combined-work rights are inferred.

## Rights decisions still required

The pinned cgi-io CMake list places multipart_parser.c and util.c in static
cgi-lib, which is linked into cgi-io. File digests are in the ledger.
The dynamic dependency list alone misses this inclusion. Retain ISC and MIT
notices. The GPL package declaration and [historical review](RC21_CGI_IO_AUDIT.md)
are supporting evidence. [Issue 31846](https://github.com/openwrt/packages/issues/31846)
and [PR 31853](https://github.com/openwrt/packages/pull/31853) were open at
review. No new author grant was found for util.c or util.h. Obtain a scoped
determination for this build or author clarification.

Both Argon font files match their SDK originals. Obtain distribution terms
for GoogleSans-Regular.woff2 and TypoGraphica.woff2 independently of the
project logo and background permissions. Chromium OS seccomp notices, kernel
and toolchain configuration, musl attribution, TLS linkage, generated web
assets and installation materials are among the remaining obligations.
The actual candidate was rejected with Rights pending. Keep the private
source dossier on hold. No signature, publication or release override.
