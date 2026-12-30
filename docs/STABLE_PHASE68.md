# Phase 68 | v1.0.0 candidate review

**HOLD**. [Build 52697499384](https://github.com/MadhukaH/CeylonWRT/actions/runs/52697499384)
at e040cced7c25da650fd57179190488c63c501e1c. See the [candidate ledger](STABLE_PHASE68.json)
for image, source and file details. Historical stable pins remain unchanged.
The existing stable verifier rejects this input at Commit. No approval is inherited.

## Verification

Both GitHub artifact ZIP digests and all seven firmware checksum entries matched.
Compared with build 52360782599, the installed set has the same 199 names.
Of 21 package metadata changes, 17 change version. Across the extracted
non-directory paths, 14 changed in content, mode, link target or presence.
Three LuCI templates/version files match after substituting the revision.
Three paths are APK bookkeeping. The remaining eight are Argon assets.

[LuCI comparison](https://github.com/openwrt/luci/compare/eb5f9cd59706ec37c3b49a28b1bd38b8058363d4...231d1eb63b1550cec50a4fcf8ae7684447804d93)
shows two changes in attendedsysupgrade, absent from the installed set.
The private dossier includes the new source archive selected by revision.
Reconcile updated feed signatures and APK identities before updating stable pins.

## Outstanding reviews

All 29 prior declarations match installed metadata. The ledger tracks each
prior path set and source reference. The 170 earlier conditional decisions
remain historical. Source selection alone does not establish compilation
or permission. Retain the [open items](STABLE_OPEN_ITEMS.csv) with these updates.

* Argon replacement verified. [Offline font sources](ARGON_FONTS.md) regenerated
  identically. Both installed fonts and both OFL texts match their pins.
  Neither old font digest was found in regular ROM files or either build
  source tar. CSS references were checked. Icon provenance and CSS credits
  remain open. No browser rendering or hardware test was performed.
* ca-bundle has 118 distinct DER certificates matching the dated Mozilla
  server-auth trust set after blacklist exclusion. Packaging and MPL notice
  scope still require review.
* cgi-io executable and all five tracked paths match. The [issue](https://github.com/openwrt/packages/issues/31846)
  and [PR](https://github.com/openwrt/packages/pull/31853) were open at review.
  The GPL package declaration does not resolve the outstanding determination
  for statically incorporated util.c and its header. Retain ISC and MIT notices
  and obtain clarification or a documented stable-specific determination.

The private input archive is for review only. Resolve remaining source and
scope questions, validate the revised evidence against the exact build,
and complete maintainer review before any distribution.
