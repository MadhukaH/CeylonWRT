# RC20 release review

## Scope and source evidence

The [RC20 build](https://github.com/MadhukaH/CeylonWRT/actions/runs/50592599431) used 062a0da0725a91686f14339b4dbb649fbba62901. The S12 PRO sysupgrade SHA-256 is 454022e8b0807fc1a88ffff7e0796dbb19f5626c0a453ea7ac4bbcc8274d65d0.

[Cloud verification](https://github.com/MadhukaH/CeylonWRT/actions/runs/50729540881) matched the independent local assembly of 267 entries. The manifest SHA-256 is e43384c83299d4050cff4b6098aac283422677f807e9def5a5c19fe4c9263f20. The bundle SHA-256 is 56e6e98f029c0bce92e9a3d77f4814d28a240d13744ed9c10e4d4fa24870f609.

The live LuCI feed changed from 4574ce50 to 5e806288 after the build. The first run rejected that change. The successful run recovered the original metadata from the digest-checked RC18 source archive and checked the OpenWrt signature, metadata pins and package hashes. The workflow depends on a temporary Actions artifact. Preserve the verified source archive before artifact expiration.

- [Package evidence](RC20_BINARY_PROVENANCE.json) covers 184 packages from signed indexes and 15 from the build SDK. The [file comparison](RC20_FILE_COMPARISON.json) has the same exceptions as RC18.
- The repository hygiene audit and eight source and clearance tests passed. These checks do not establish absence of vulnerabilities.
- Preserve the [inventory and notices](RC20_INVENTORY.md). The [cgi-io issue](https://github.com/openwrt/packages/issues/31846) and [license proposal](https://github.com/openwrt/packages/pull/31853) remain open. The package recipe and individual source notices differ. Unmarked contributions require further clarification.

## Controlled power cycles

1. Automatic restoration succeeded. The first JSON sample reported no enabled bands. Direct modem and JSON rechecks confirmed 3, 8 and 40. Five USB-bound pings succeeded.
2. The modem handler reported a CFUN=0 error with radio on. The watchdog reconnected LTE once. Carrier, IPv4, bands 3, 8 and 40 and five USB-bound replies were confirmed.
3. Restore verified the saved mask on attempt one, then brought up LTE. The service did not confirm the access technology immediately. The watchdog confirmed carrier and IPv4. All five USB-bound pings succeeded.

All three boot IDs differed. Each test ended with serving band 8, AcT 16, the saved mask active, DNS working, both wireless APs running and one wwan entry. The 22 tracked settings files remained unchanged. Final checks showed WAN input and forwarding set to REJECT, WPA2-CCMP on both radios and HTTPS redirection enabled. The temporary test key was revoked. No factory reset was performed.

## Decision

The three controlled recovery tests passed on this device. The extended soak was waived and remains unmeasured. The early empty status sample and CFUN error warrant follow-up. The handler checks the mask once two seconds after applying it and can return before the outer verification retry. Investigate with bounded read-only retries and keep command errors visible.

Hold public release pending the licensing review and a release workflow bound to RC20. The existing release gate rejects this build commit. This review grants no publication approval.
