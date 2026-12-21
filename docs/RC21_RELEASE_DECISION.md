# RC21 final candidate review

**Conditional pre-release clearance approved by the maintainer for RC21 only.** This decision covers the exact build commit and source SHA-256 below. Publishing requires a separate manual decision. No legal warranty or upstream approval is claimed.

[Build 50732352301](https://github.com/MadhukaH/CeylonWRT/actions/runs/50732352301) used commit cb809ee82b070ab9209803f91dc8a95498095003 for the TOZED ZLT S12 PRO. The sysupgrade image SHA-256 is 03dd8fac0ec0d7af4cd3c9d64509ccf5a2aef9fb0895dc53b2a3803b0e2080a7.

[Source run 50735947105](https://github.com/MadhukaH/CeylonWRT/actions/runs/50735947105) verified 267 entries. The independent local assembly matched the cloud manifest a2a687f5a4906f116f3fd15a3ff92989a8869b75d48f465504ff8bc33e0b54fb and bundle 434b48632809aff9580dbfdff9c33904a39d068adb585a9b487824954a9a6eb1 (SHA-256).

- [Package provenance](RC21_BINARY_PROVENANCE.json) covers 184 signed-index and 15 same-build SDK packages. The [comparison](RC21_FILE_COMPARISON.json) retains the RC20 exception list. Unchanged authenticated package identities reused previously checked file metadata. LuCI moved to 5e806288 and the band manager is 1.0.0-r2.
- Preserve [license notices](RC21_INVENTORY.md). The [cgi-io question](https://github.com/openwrt/packages/issues/31846) and [proposed clarification](https://github.com/openwrt/packages/pull/31853) remain open. See the independent determination below.
- Mock tests verified a delayed mask without repeating a radio cycle. Command errors remain explicit. Early UI reads during modem initialization remain unverified on hardware.
- The manual draft workflow accepts v1.0.0-rc21 with build 50732352301, artifact ceylonwrt-v1.0.0-rc21-tozed_zlt-s12-pro and matching source run 50735947105. It must check this exact commit and bundle. Artifacts must still be available at dispatch. No draft or public release was created.

## Phase 18 hardware evidence

A settings-preserving upgrade from RC20 on a TOZED ZLT S12 PRO retained all 22 compared settings. The operator reported three power cycles. Two distinct post-upgrade boot IDs were recorded after the upgrade reboot. Only the final cycle has a full health check. No factory reset or 24-hour soak was verified.

On the final boot the LT72-A returned a zero mask. The restore service applied B3/B8/B40 on attempt one. The watchdog confirmed LTE registration, stable usb0 carrier and IPv4 on LTE_4. Band 8 was serving with AcT 7. Five of five pings returned, DNS and trusted HTTPS worked on the test PC, both Wi-Fi APs were active and firewall validation passed.

## Pre-publication checks

Both workflow dispatches above succeeded. The local firmware and source bundle hashes matched the recorded values. [Validation](https://github.com/MadhukaH/CeylonWRT/actions/runs/50737192709) and [security checks](https://github.com/MadhukaH/CeylonWRT/actions/runs/50737192853) passed on the later main branch. Those checks do not rebuild the candidate.

## Conditions of distribution

The [independent cgi-io audit](https://github.com/MadhukaH/CeylonWRT/blob/main/docs/RC21_CGI_IO_AUDIT.md) supports distribution under GPL-2.0-or-later at package level with the original ISC and MIT notices. Both developers who changed util.c also updated the GPL-declared recipe to include their changes. The unmarked edits have no separate express grant. The maintainer accepted this residual uncertainty for the identified pre-release. Reassess if upstream evidence changes.

Keep the license texts including GPLv2, this notice file, MediaTek notice and all corresponding source archives available alongside the binary, including the exact project, SDK, build scripts, feed recipes and upstream inputs. Preserve notices with copies. Do not distribute the firmware alone. Recheck availability before dispatch. Firmware and upstream source artifacts were scheduled to expire on 2027-01-20 UTC.

## cgi-io notices for binary recipients

```text
cgi-io upstream file notices
Source commit 31cb3c89f02d918d7f17bf62a80c852fc38a1ca1

main.c
/*
 * cgi-io - LuCI non-RPC helper
 *
 *   Copyright (C) 2013 Jo-Philipp Wich <jo@mein.io>
 *
 * Permission to use, copy, modify, and/or distribute this software for any
 * purpose with or without fee is hereby granted, provided that the above
 * copyright notice and this permission notice appear in all copies.
 *
 * THE SOFTWARE IS PROVIDED "AS IS" AND THE AUTHOR DISCLAIMS ALL WARRANTIES
 * WITH REGARD TO THIS SOFTWARE INCLUDING ALL IMPLIED WARRANTIES OF
 * MERCHANTABILITY AND FITNESS. IN NO EVENT SHALL THE AUTHOR BE LIABLE FOR
 * ANY SPECIAL, DIRECT, INDIRECT, OR CONSEQUENTIAL DAMAGES OR ANY DAMAGES
 * WHATSOEVER RESULTING FROM LOSS OF USE, DATA OR PROFITS, WHETHER IN AN
 * ACTION OF CONTRACT, NEGLIGENCE OR OTHER TORTIOUS ACTION, ARISING OUT OF
 * OR IN CONNECTION WITH THE USE OR PERFORMANCE OF THIS SOFTWARE.
 */

multipart_parser.c and multipart_parser.h
/* Based on node-formidable by Felix Geisendörfer
 * Igor Afonov - afonov@gmail.com - 2012
 * MIT License - http://www.opensource.org/licenses/mit-license.php
 */

The upstream parser header refers to the MIT license. Standard MIT text follows.

MIT License

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```
