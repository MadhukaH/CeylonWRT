# Phase 64 | Stable 1.0.0 distribution review

**HOLD** for build 52360782599, commit c70b8fe9bd5ed3dc2fc62f981252c01a51c727a1.
The [review](STABLE_PHASE64.json) covers the 117 outstanding Phase 63 entries.
There are 33 additional conditional engineering decisions, bringing the total to
115 of 199. See the [84 open items](STABLE_OPEN_ITEMS.csv) for 68 source
obligations, 15 scope questions and one external determination.

## Scope

The evidence check pins the ledger and [notices](STABLE_PHASE64_NOTICES.txt),
checks the previous pending set, and hashes 1,346 regular ROM paths including
232 in the newly assessed payloads. Other entries include links. Source
samples exclude some headers, large files, compressed inputs and generated
files. A zero sample count means no files in that sample, not absent source.
SPDX hits include unrelated optional units. Neither a hit nor a matching
binary hash proves rights. Pending entries received inventory and evidence
triage, not exhaustive object or linked dependency clearance.

- Nine LuCI packages map to htdocs or root paths. Keep original sources,
  notices and change records for minification. Three plugin decisions retain
  ISC file terms alongside the package terms where they differ.
- Five library or ubus decisions require LGPL source and replacement rights.
  The uci CLI and unmarked libnl-tiny unl.c remain separate questions.
- Six collectd plugins explicitly limit GPL to version 2. The network plugin
  specifies LGPL 2.1 only. Keep the SDK inputs and plugin notices. The daemon
  and SDK iwinfo plugin remain open.
- Four Linux modules carry legacy GPL grants. Supply complete matching
  sources, patches and build scripts. The kernel remains open.
- getrandom, fwtool, wireless-regdb, uclient-fetch and jsonfilter are scoped
  to the recorded payloads. Preserve the database patch and the Regents
  and LEMON notices. Keep the earlier notice files with these extracts.

## cgi-io

The pinned net/cgi-io recipe specifies 31cb3c89f02d918d7f17bf62a80c852fc38a1ca1,
release 1 and GPL-2.0-or-later. No local ROM delta was recorded. Retain ISC
for main.c and MIT for the parser. The upstream discussion distinguishes
the recipe header from the package declaration. Neither [issue 31846](https://github.com/openwrt/packages/issues/31846)
nor [PR 31853](https://github.com/openwrt/packages/pull/31853) contained
a specific author grant for util.c and util.h at review. Both were open.
Obtain clarification or a documented determination for the stable candidate.
The [RC21 history](RC21_CGI_IO_AUDIT.md) provides context only.

## Release decision

Keep the private source inputs on hold. Verify remaining compiled objects,
linked terms, modified overlays and source completeness before signing the
review and assembling a distribution archive. The stable gate rejected
the real candidate with Rights pending. No signature or clearance was issued.
