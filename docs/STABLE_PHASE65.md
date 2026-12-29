# Phase 65 | Stable distribution decision

**HOLD** for build 52360782599, commit c70b8fe9bd5ed3dc2fc62f981252c01a51c727a1.
The [ledger](STABLE_PHASE65.json) covers the exact 84 pending entries from
Phase 64. There are 23 additional conditional engineering decisions for the
installed payloads, bringing the total to 138 of 199. See [61 holds](STABLE_OPEN_ITEMS.csv)
for 50 source obligations, 10 scope reviews and one external determination.

## Evidence and limits

The local scan read ELF PT_DYNAMIC segments from the pinned SquashFS, including
stripped binaries, and joined DT_NEEDED names to DT_SONAME or installed file
basenames across the full inventory. Each of 329 references from 90 objects
had a single candidate provider package. The scan covers 58 packages with
dynamic objects. An empty map does not establish absence of static code,
kernel dependencies, interpreted imports or runtime plugin loading.
CI checks the pinned ledger, provider membership and Phase 64 ROM hashes.
It does not repeat ELF extraction. Patch targets are hints from available
recipe trees. The patch digest covers sorted concatenated recipe patch
contents, not a record of which patches were applied. SDK iwinfo has its
own patch digest. No reproducible rebuild is claimed.

## New decisions

- urandom-seed, wwan and wifi-scripts mapped to the GPL recipes and source
  files, including the WWAN dash-to-colon rename. The iwinfo device table
  and OpenWrt public key matched source bytes. This grants no signing authority.
- The iwinfo library carries GPLv2 headers. The SDK adds collectd iwinfo
  under GPLv2 only. The GPIO hotplug driver is in the OpenWrt source tree.
  The RNG module uses the GPL option of legacy headers.
- chat/Makefile.am selects only chat.c with its MIT grant. The executable
  directly needs libc and libgcc. The PPP umbrella declaration remains in
  the inventory. No decision on other PPP components follows.
- ucode, libucode, libubox, jshn and uhttpd-mod-ubus have scoped notice
  records. Preserve the AVL terms and the original source headers.
- The UCI CLI and shell wrapper use the GPLv2 route. Preserve the different
  terms for its linked library. px5g uses LGPL 2.1. For mbedTLS and libcap
  the review selects GPL options under the upstream dual licenses.
- Retain iw upstream permission and recipe conditions. libuv requires its
  extra notices. LuCI Status and Bootstrap retain original sources, artwork
  attribution and change records under their Apache recipes.
- Keep [notice extracts](STABLE_PHASE65_NOTICES.txt) with all earlier notices
  and complete source. No standalone APK, combined distribution or trademark
  clearance is implied. Conditional decisions depend on meeting these terms.

## Unresolved decisions

The cgi-io executable directly references libc, libgcc, libubox and libubus.
These references do not resolve util.c or util.h. The pinned upstream
revision remains 31cb3c89f02d918d7f17bf62a80c852fc38a1ca1. Preserve the
[prior history](RC21_CGI_IO_AUDIT.md), ISC main and MIT parser notices.
[Issue 31846](https://github.com/openwrt/packages/issues/31846) and
[PR 31853](https://github.com/openwrt/packages/pull/31853) were still open
at review. No new author grant was found. Request a stable-specific rights
determination or clarification. Do not transfer RC21 approval.

The musl aggregate MIT terms require component notice review. GCC runtime
texts are available but compilation eligibility is unresolved. OpenSSL
provider configuration, kernel build inputs, BusyBox applets and modified
service or theme files remain open. Keep the private archive on hold.
The real candidate failed closed with Rights pending. No signature, final
distribution archive or release authorization was generated.
