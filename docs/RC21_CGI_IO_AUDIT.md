# RC21 cgi-io redistribution audit

## Finding

The historical record supports conditional distribution of this exact, unmodified OpenWrt package in RC21 under GPL-2.0-or-later at package level with the ISC and MIT notices preserved. A maintainer can reasonably act on this evidence without waiting for [issue 31846](https://github.com/openwrt/packages/issues/31846) or [PR 31853](https://github.com/openwrt/packages/pull/31853). Both were open at review. Neither supplies permission. This engineering determination relies on the existing package declaration, original grants and authors' conduct. It cannot establish a definitive license for each unmarked contribution or guarantee title. Seek counsel or direct confirmation if that uncertainty is unacceptable. Reopen this decision on contrary evidence.

## Chain of custody

- [RC21 provenance](RC21_BINARY_PROVENANCE.json) records cgi-io 2026.07.21~31cb3c89-r1, mipsel_24kc, signed packages index, GPL-2.0-or-later. The local APK SHA-256 matches the recorded 36914087d50bca7c8f1ace4ef14f3c42a5c23940d8b7233757fb5f95bf168e5b. The installed identity is the first 20 bytes of the recorded package identity, a separate value. The [file comparison](RC21_FILE_COMPARISON.json) records two files and four links matched, zero changes, omissions or skips. This check uses the project's signed-index review and does not claim a reproducible rebuild.
- [Recipe](https://github.com/openwrt/packages/blob/f36e3e98df4472c65e1e53c87a92894af0ac58ce/net/cgi-io/Makefile) pins [31cb3c89f02d918d7f17bf62a80c852fc38a1ca1](https://github.com/openwrt/cgi-io/tree/31cb3c89f02d918d7f17bf62a80c852fc38a1ca1). The nested archive in the [reviewed bundle](RC21_RELEASE_DECISION.md) matched PKG_MIRROR_HASH ecb2ce93b5f62d9fa35ca2b514faa5ef14e462d782bc1dd0de0e4b2ecabcec71. All 28 paths matched Git blobs byte for byte. Both copies of [the notices](../licenses/cgi-io-notices.txt) matched SHA-256 25ae70c8fc2c80b298136cb57849df5fcbddf7e25df88e48809b41175a88f84e.
- Full GitHub mirror clone, non-shallow, git fsck passed. Canonical https://git.openwrt.org/project/cgi-io.git advertised the same HEAD and master. Reviewed all 43 reachable commits and 88 distinct file blobs across snapshots for notices and provenance. No other branch or tag was advertised. Scope excludes private, deleted or unreachable history and independent predecessor projects. Git authorship and sign-offs identify contributors, not necessarily copyright owners.

## File findings

- John Crispin imported the project in 2015. The [original main.c](https://github.com/openwrt/cgi-io/blob/6b1ce74c16634faf54fe867f5cfaed78ed4d159b/src/main.c) credits Jo-Philipp Wich, 2013. Its ISC grant survived every revision. c298c5f updated the email. Daniel Golle integrated a luci2-io-helper change signed by Florian Eckert in 504a51f. Preserve Wich's notice for the original code and extracted functions.
- multipart_parser.c and .h credit Igor Afonov (2012) and identify Felix Geisendörfer's node-formidable as antecedent. Both identify MIT throughout. Preserve the attribution block and full MIT terms. Petr Štetiar modified the parser in 232659d. No contradictory notice appeared.
- d2907bd moved the source tree. b99aa8a removed the packaging Makefile when the project became standalone. Its message explains that organizational change. It contains no express relicensing. In 6b0615b Petr Štetiar extracted parse_command, postdecode, datadup, canonicalize_path and urldecode from main.c into util.c and introduced util.h with declarations and POST_LIMIT. ed8ce0d split postdecode_fields for testing and 09f9ac5 corrected a bound. Hauke Mehrtens added pointer clearing and a comment in 31cb3c8. Git blame -w -C -C -C attributes 252 of 294 util.c lines to src/main.c and 42 to util.c. Author counts are Wich 169, Crispin 83, Štetiar 34 and Mehrtens 8. This heuristic supports lineage only. The new header and edits lack independent grants. Do not label all of util.c ISC.
- CMakeLists.txt originated in the package with Crispin. Florian Fainelli changed include lookup in 7b15883 while updating the GPL-declared recipe. Štetiar and Mehrtens made later build changes. It builds main.c with a static library from util.c and multipart_parser.c and links ubus and ubox. The 20 tests paths, .gitignore and .gitlab-ci.yml are ancillary. Tests are conditional on UNIT_TESTING. Retain these files with the original source and package terms. The standalone tree has no general LICENSE file.
- All 43 commit messages contain a Signed-off-by trailer. The [DCO](https://developercertificate.org/) supports an inference of authority under indicated project terms. It does not select a license or establish authority conclusively.

## Why package terms carry weight

The 2015 Makefile expressly distinguished its own GPLv2 header from PKG_LICENSE GPL-2.0+. The 2019 SPDX normalization 6e49992 changed the latter to GPL-2.0-or-later. Across 31 Makefile revisions reachable through the RC21 feed path, seven used the original spelling and 24 the normalized spelling.

The strongest evidence for the unmarked work is the direct overlap between source and packaging authors. Štetiar explicitly retained the package license on [separation](https://github.com/openwrt/packages/commit/08be3279423ed19554905d9cf00a508be0586107) and [updated the recipe](https://github.com/openwrt/packages/commit/351e4e01c597a13f7c20f76884310996e432e230) to ab4c347 containing his utility, build and test changes. Mehrtens [updated that same declaration-bearing recipe](https://github.com/openwrt/packages/commit/f36e3e98df4472c65e1e53c87a92894af0ac58ce) to his precise 31cb3c89 fix. This is evidence of intended package distribution. It leaves room for a different file-level interpretation. Metadata alone cannot grant rights belonging to third parties.

## Distribution conditions

Use the GPLv2 option of the package declaration. Follow [GPLv2 sections 1–3 and 6](https://opensource.org/license/gpl-2.0) including the license text, notices, applicable modification records, no extra restrictions and equivalent access to complete corresponding machine-readable source from the same download location. Include build and installation scripts, recipe snapshots, SDK and project sources. Retain [ISC](https://opensource.org/license/isc-license-txt) and [MIT](https://opensource.org/license/mit) notices with every distributed copy including binary distributions. Keep the source available alongside binaries. Do not rely on expiring Actions links. Reassess standalone APK distribution, modifications or other builds separately.

## Upstream commit ledger

Commit | Author date | Author | Subject
---|---|---|---
| [6b1ce74c](https://github.com/openwrt/cgi-io/commit/6b1ce74c16634faf54fe867f5cfaed78ed4d159b) | 2015-10-01 | John Crispin | cgi-io: add a small helper cgi that can be used by RPCD based UIs |
| [c298c5f9](https://github.com/openwrt/cgi-io/commit/c298c5f96fbc7238a543ba2e415e8bb5f6e3c5c5) | 2016-06-07 | Jo-Philipp Wich | treewide: replace my defunct email address |
| [7b158838](https://github.com/openwrt/cgi-io/commit/7b1588384291ef5f19145010bd0f33e15d221c79) | 2017-06-18 | Florian Fainelli | cgi-io: Find and search for libubus.h |
| [504a51fb](https://github.com/openwrt/cgi-io/commit/504a51fba618b9f7bf46693714bb672c49fc3323) | 2017-06-19 | Daniel Golle | cgi-io: merge changes from luci2-io-helper |
| [96c658a5](https://github.com/openwrt/cgi-io/commit/96c658a532aed6f02e36bdbdb9bec6ad2c290c95) | 2017-08-18 | Jo-Philipp Wich | cgi-io: fix stray semicolon |
| [4e6ab173](https://github.com/openwrt/cgi-io/commit/4e6ab17306ee8435d9addc3f943deccbe6d06fb3) | 2017-11-13 | Jo-Philipp Wich | cgi-io: support SHA256 checksums for file uploads |
| [8f3dfdf0](https://github.com/openwrt/cgi-io/commit/8f3dfdf03b1121c54f60ff2fb3fc1bc2680089b7) | 2019-05-30 | Jianhui Zhao | cgi-io: Fix bug |
| [e8e481e6](https://github.com/openwrt/cgi-io/commit/e8e481e6183a4922b2db0880a47df906fabd892f) | 2019-08-30 | Jo-Philipp Wich | cgi-io: require whitelisting upload locations |
| [6e499925](https://github.com/openwrt/cgi-io/commit/6e49992585765c24b37103e201b979514c5fc58b) | 2019-09-02 | Sven Eckelmann | treewide: Change .*GPL.*+ licenses to SPDX compatible identifier |
| [b0ad324e](https://github.com/openwrt/cgi-io/commit/b0ad324eda9f5ba0405b4707aee229eefd1569a8) | 2019-09-13 | Jo-Philipp Wich | cgi-io: use different acl scopes for path and command permissions |
| [c6968635](https://github.com/openwrt/cgi-io/commit/c6968635f50cef03d184645b8022a3ebf92df84e) | 2019-09-13 | Jo-Philipp Wich | cgi-io: add download operation |
| [14c38aa9](https://github.com/openwrt/cgi-io/commit/14c38aa9017545b338d4b3ced7f822f89965d562) | 2019-09-13 | Jo-Philipp Wich | cgi-io: pass appropriate HTTP error codes to failure() |
| [156b7112](https://github.com/openwrt/cgi-io/commit/156b7112ab38e7caa2f6488e6fbe73c5b8edda41) | 2019-09-13 | Jo-Philipp Wich | cgi-io: use splice() to stream backup archive |
| [472ee538](https://github.com/openwrt/cgi-io/commit/472ee5381996a2d32137102ba0fc191e1ae4850f) | 2019-10-08 | Ansuel Smith | cgi-io: fix read after end errors |
| [c0c550f4](https://github.com/openwrt/cgi-io/commit/c0c550f4952090a022b7d1a2e0a506b523441ab0) | 2019-10-11 | Petr Štetiar | cgi-io: cmake: fix libraries lookup |
| [b015cff3](https://github.com/openwrt/cgi-io/commit/b015cff30516c904217961f035d38bc025f26a52) | 2019-10-11 | Petr Štetiar | cgi-io: cmake: enable extra compiler warnings |
| [1dfec06e](https://github.com/openwrt/cgi-io/commit/1dfec06e304bc48889b30f759a4addca2188e14b) | 2019-10-11 | Petr Štetiar | cgi-io: iron out extra compiler warnings |
| [bd04a5d8](https://github.com/openwrt/cgi-io/commit/bd04a5d8dcc99d486f708af96b81f3cb66f1903e) | 2019-12-13 | Jo-Philipp Wich | cgi-io: implement exec action |
| [988c9ae3](https://github.com/openwrt/cgi-io/commit/988c9ae3568c3d9e7b720bd448880ce030c3cc48) | 2019-12-18 | Jo-Philipp Wich | cgi-io: close pipe descriptors early |
| [3d5aa143](https://github.com/openwrt/cgi-io/commit/3d5aa1436185913c2611deb5b2b51b65744f1e0f) | 2020-02-10 | Jo-Philipp Wich | cgi-io: use dynamic memory for post decoding, support proc files |
| [c2ac5819](https://github.com/openwrt/cgi-io/commit/c2ac5819779a9b3b2dd0be3105f0d10d9878011e) | 2020-02-22 | Jo-Philipp Wich | cgi-io: use O_TMPFILE for uploads and attempt to directly link target file |
| [03ab4b3c](https://github.com/openwrt/cgi-io/commit/03ab4b3c76e220c4da3ea062851d28a8ab883cee) | 2020-02-27 | Jo-Philipp Wich | cgi-io: fix compilation against uClibc |
| [d2907bd1](https://github.com/openwrt/cgi-io/commit/d2907bd12986c7b582adcf0f186d97fed399963b) | 2020-10-11 | Petr Štetiar | Remove src subdir |
| [b99aa8a6](https://github.com/openwrt/cgi-io/commit/b99aa8a64cca4d6d6adc8ce3b851ca1e9a56bdf5) | 2020-10-11 | Petr Štetiar | Remove Makefile |
| [8e5719b3](https://github.com/openwrt/cgi-io/commit/8e5719b37a67925674bb3c5524a1ad3fa138a064) | 2020-10-11 | Petr Štetiar | Fix warnings reported by clang-10 static analyzer |
| [232659da](https://github.com/openwrt/cgi-io/commit/232659da19a4c08c499735fa0a07abc9b3cf3c73) | 2020-10-11 | Petr Štetiar | Fix possible NULL dereference |
| [a0ed2c9a](https://github.com/openwrt/cgi-io/commit/a0ed2c9a7a725781f8d3d5cb3524665273f0dd68) | 2020-10-11 | Petr Štetiar | Fix clang compiler errors |
| [6b0615b7](https://github.com/openwrt/cgi-io/commit/6b0615b728ede4290c15526b3ed0151d9d78da91) | 2020-10-11 | Petr Štetiar | Refactor utility functions into static library |
| [a6158181](https://github.com/openwrt/cgi-io/commit/a615818198005732f587c09d43cc7f0540a52043) | 2020-10-11 | Petr Štetiar | Add fuzzing of multipart_parser |
| [ed8ce0d5](https://github.com/openwrt/cgi-io/commit/ed8ce0d5d28b745cfe9b2eda0d70f9ce4b147092) | 2020-10-11 | Petr Štetiar | Add fuzzing of utility functions |
| [09f9ac50](https://github.com/openwrt/cgi-io/commit/09f9ac5066ee71f7cc1d5a6401dfa7f49d1dd677) | 2020-10-11 | Petr Štetiar | Fix off-by-one in postdecode_fields |
| [57f1c4f1](https://github.com/openwrt/cgi-io/commit/57f1c4f18cb61f426e729dcac2a4f21a64f66010) | 2020-10-11 | Petr Štetiar | Add .gitignore |
| [2f525417](https://github.com/openwrt/cgi-io/commit/2f525417b5dfa2daa3d0f0f56dd1e619be34af53) | 2020-10-11 | Petr Štetiar | Add initial GitLab CI support |
| [21831f45](https://github.com/openwrt/cgi-io/commit/21831f45d16d0e95102f0a9ffea2dfbafc9da6ce) | 2020-10-12 | Petr Štetiar | Disable session ACLs during unit testing |
| [7b4e3241](https://github.com/openwrt/cgi-io/commit/7b4e3241e1bd3ea123b12a7b4d1754af9e1b5442) | 2020-10-12 | Petr Štetiar | tests: add cgi-io built with clang sanitizers |
| [ab4c3471](https://github.com/openwrt/cgi-io/commit/ab4c3471b26179b6e1decfb6ca27c4a87df9a0a4) | 2020-10-12 | Petr Štetiar | tests: add cram based unit tests |
| [98cef9dd](https://github.com/openwrt/cgi-io/commit/98cef9dda63623eff07bd574ad7c98ef282af18d) | 2021-09-08 | Jo-Philipp Wich | Retry splice() syscall on EINTR |
| [901b0f04](https://github.com/openwrt/cgi-io/commit/901b0f0463c9d16a8cf5b9ed37118d8484bc9176) | 2022-08-10 | Jo-Philipp Wich | main: fix two one-byte overreads in header_value() |
| [d4b9fb11](https://github.com/openwrt/cgi-io/commit/d4b9fb115c3d9fecb2ebde2fa7b4dd88aa856dff) | 2025-10-04 | Hauke Mehrtens | build: require CMake >= 3.10 due to dropped legacy support |
| [658b14bd](https://github.com/openwrt/cgi-io/commit/658b14bda2a0fb617fa456401daee61aae42c805) | 2025-09-01 | Richard Yu | main: Add `stderr` option for cgi-exec to redirect stderr to stdout |
| [72990b74](https://github.com/openwrt/cgi-io/commit/72990b7489872112df31c94032637c907760bae4) | 2026-06-27 | Hauke Mehrtens | main: canonicalize download path before ACL check |
| [7314451c](https://github.com/openwrt/cgi-io/commit/7314451cb99692c0862a70c3307ee08bd2fbd9c0) | 2026-06-27 | Hauke Mehrtens | main: canonicalize exec path before ACL check |
| [31cb3c89](https://github.com/openwrt/cgi-io/commit/31cb3c89f02d918d7f17bf62a80c852fc38a1ca1) | 2026-07-19 | Hauke Mehrtens | main, util: fix use-after-free on malformed POST field decoding |

## Reviewed package recipe snapshots

- [08be3279](https://github.com/openwrt/packages/blob/08be3279423ed19554905d9cf00a508be0586107/net/cgi-io/Makefile) PKG_LICENSE:=GPL-2.0-or-later
- [0b85489a](https://github.com/openwrt/packages/blob/0b85489a97a91c168ce55c12b894c9704d3d9f3c/net/cgi-io/Makefile) PKG_LICENSE:=GPL-2.0+
- [209070b5](https://github.com/openwrt/packages/blob/209070b5cea8200b21f165b88a46b88f05ec803c/net/cgi-io/Makefile) PKG_LICENSE:=GPL-2.0-or-later
- [22be9a1c](https://github.com/openwrt/packages/blob/22be9a1c0173a232d651059d84145bb6f51d3f67/net/cgi-io/Makefile) PKG_LICENSE:=GPL-2.0+
- [272f55e8](https://github.com/openwrt/packages/blob/272f55e87f0731b3f04aefd39598a127b317abf4/net/cgi-io/Makefile) PKG_LICENSE:=GPL-2.0-or-later
- [2e654b19](https://github.com/openwrt/packages/blob/2e654b19f38f1f941c70a5adcdac6311234362c3/net/cgi-io/Makefile) PKG_LICENSE:=GPL-2.0-or-later
- [351e4e01](https://github.com/openwrt/packages/blob/351e4e01c597a13f7c20f76884310996e432e230/net/cgi-io/Makefile) PKG_LICENSE:=GPL-2.0-or-later
- [39087eba](https://github.com/openwrt/packages/blob/39087eba18011ca1e064c8e356ee33533be760db/net/cgi-io/Makefile) PKG_LICENSE:=GPL-2.0-or-later
- [443c6c1c](https://github.com/openwrt/packages/blob/443c6c1c17e29466cc81f44504602d66d993bf86/net/cgi-io/Makefile) PKG_LICENSE:=GPL-2.0-or-later
- [46d0799c](https://github.com/openwrt/packages/blob/46d0799c43e31ca04108cfb31b59486f1a7989db/net/cgi-io/Makefile) PKG_LICENSE:=GPL-2.0+
- [49cfc2a3](https://github.com/openwrt/packages/blob/49cfc2a32bed77b19ec6b161d8434d0ea238452c/net/cgi-io/Makefile) PKG_LICENSE:=GPL-2.0-or-later
- [4f4a7e95](https://github.com/openwrt/packages/blob/4f4a7e9532e55a16336b79b74b5fb0236e365279/net/cgi-io/Makefile) PKG_LICENSE:=GPL-2.0-or-later
- [535b2b6b](https://github.com/openwrt/packages/blob/535b2b6bd8a7f7a0a7a6914c8091619ea6f8961f/net/cgi-io/Makefile) PKG_LICENSE:=GPL-2.0-or-later
- [63ea5296](https://github.com/openwrt/packages/blob/63ea52965fb5aa9064c7b9f0e68d6bb81c55bd0f/net/cgi-io/Makefile) PKG_LICENSE:=GPL-2.0+
- [830e5276](https://github.com/openwrt/packages/blob/830e5276a3e3b0e08e167a25c8b31ef020cdd301/net/cgi-io/Makefile) PKG_LICENSE:=GPL-2.0-or-later
- [8c22db65](https://github.com/openwrt/packages/blob/8c22db653158e8c4edf4fdd0e0554a603b96a655/net/cgi-io/Makefile) PKG_LICENSE:=GPL-2.0-or-later
- [a31b7320](https://github.com/openwrt/packages/blob/a31b7320077c340268d31642ded69cc66fbc230c/net/cgi-io/Makefile) PKG_LICENSE:=GPL-2.0-or-later
- [a8b4a283](https://github.com/openwrt/packages/blob/a8b4a28372645c93621008b2563c00ce6cdd739f/net/cgi-io/Makefile) PKG_LICENSE:=GPL-2.0-or-later
- [ab2a2b08](https://github.com/openwrt/packages/blob/ab2a2b080d4143bfbbd8584a39999ef998905dd2/net/cgi-io/Makefile) PKG_LICENSE:=GPL-2.0-or-later
- [b2a890f6](https://github.com/openwrt/packages/blob/b2a890f6adb9014a6db38c0b4231c42598a8512d/net/cgi-io/Makefile) PKG_LICENSE:=GPL-2.0-or-later
- [bb6cdb80](https://github.com/openwrt/packages/blob/bb6cdb804cc4db12cca776f559baa6d989a992ec/net/cgi-io/Makefile) PKG_LICENSE:=GPL-2.0-or-later
- [bbb1ea73](https://github.com/openwrt/packages/blob/bbb1ea7345f367ed675dcfe40e36ac32ddf8a2e1/net/cgi-io/Makefile) PKG_LICENSE:=GPL-2.0-or-later
- [c8a86c8c](https://github.com/openwrt/packages/blob/c8a86c8c8e1925eb7d84c52e702c4be5fc8ac76b/net/cgi-io/Makefile) PKG_LICENSE:=GPL-2.0-or-later
- [db8e0fde](https://github.com/openwrt/packages/blob/db8e0fdea454c3b07d859935de5a7d3714fd72ac/net/cgi-io/Makefile) PKG_LICENSE:=GPL-2.0-or-later
- [dde503da](https://github.com/openwrt/packages/blob/dde503da13d5d0541187e81eda15e7693f38cb4f/net/cgi-io/Makefile) PKG_LICENSE:=GPL-2.0-or-later
- [e684ab6e](https://github.com/openwrt/packages/blob/e684ab6e76e70921d981942faaef860f2917bd8e/net/cgi-io/Makefile) PKG_LICENSE:=GPL-2.0-or-later
- [e7b5bdd9](https://github.com/openwrt/packages/blob/e7b5bdd9e90443bcb78f8d7f90e01a2b8d215991/net/cgi-io/Makefile) PKG_LICENSE:=GPL-2.0+
- [ed965cf1](https://github.com/openwrt/packages/blob/ed965cf16fd9ee6a798322b7b73f8c509295f19d/net/cgi-io/Makefile) PKG_LICENSE:=GPL-2.0-or-later
- [f36e3e98](https://github.com/openwrt/packages/blob/f36e3e98df4472c65e1e53c87a92894af0ac58ce/net/cgi-io/Makefile) PKG_LICENSE:=GPL-2.0-or-later
- [f6f750ad](https://github.com/openwrt/packages/blob/f6f750ad1784aa398223db00669a262a902c1572/net/cgi-io/Makefile) PKG_LICENSE:=GPL-2.0+
- [fe31939c](https://github.com/openwrt/packages/blob/fe31939c0eb6d30dfc34ee625246e00c57880856/net/cgi-io/Makefile) PKG_LICENSE:=GPL-2.0+
