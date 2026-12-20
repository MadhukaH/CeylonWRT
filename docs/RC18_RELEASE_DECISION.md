# RC18 release decision

**Hold public firmware publication.** Cold boot failed to recover LTE automatically on the TOZED ZLT S12 PRO. Keep the existing release gate closed for RC18.

## Hardware test

A settings-preserving upgrade to RC18 passed. After a separate physical power cycle, the boot ID changed and all 22 tracked settings files retained their hashes. Both Wi-Fi radios started. The firewall passed fw4 check with one wwan entry and no pending UCI changes. No factory reset was performed.

The saved selection was 3, 8 and 40. The modem returned a zero mask and AcT 3 (EDGE). The startup service logged "Cannot confirm LTE band mask; skipping restore." The second mask read failed and the one-shot service stopped. The reason for the failed read is unknown. A manual rerun restored the saved selection on the first attempt and confirmed AcT 7. A subsequent USB data probe lost five of five packets. A later router check confirmed LTE_4 up on usb0 with five of five replies. Both Ethernet-bound TLS probes also succeeded. Manual recovery does not clear the startup failure. Retest automatic band restoration and data connectivity on a new build after a physical power cycle. Extended stability testing remains unverified.

## Source and package review

[Build 50583580506](https://github.com/MadhukaH/CeylonWRT/actions/runs/50583580506) used commit dd5a6052b6a86cdcd54ad068ee2e20ba164e686a. Image SHA-256 was 807189904fbb86d72b30e2cb0fff70bc39d583c3be3d811e0bfa85cb05f0145d.

The [verified run](https://github.com/MadhukaH/CeylonWRT/actions/runs/50587220534) and independent local assembly matched across 267 entries. Manifest SHA-256 was 4143ef281c46e6916ba0d095c553be54e23cdd92be8839692fa4f51b5deb1552. Bundle SHA-256 was 3f5d267cab07718c592754e2953d9c8731f88194003236b8b4515125bf8ddb62.

- [199 package identities](RC18_BINARY_PROVENANCE.json) matched the manifest. Five signed indexes cover 184 packages and the same build's SDK accounts for 15. Only luci-app-atcommands changed identity from RC17. Its file metadata and all 453 SDK source files matched.
- [File comparison](RC18_FILE_COMPARISON.json) found 1,705 matching files and 186 matching symlinks with no missing or skipped entries. Of 16 differences from packages, 15 matched RC17. The sole new difference removes the duplicate wwan append from etc/board.d/02_network.
- Retain the [inventory](RC18_INVENTORY.md), source archives and notices described in the [RC17 review](RC17_RELEASE_DECISION.md). The cgi-io recipe and file notices differ. Attribution of unmarked contributions remains uncertain. These results establish package provenance within the reviewed scope and do not certify legal compliance or exact compiler inputs.
