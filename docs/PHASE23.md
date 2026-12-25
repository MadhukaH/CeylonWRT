# Development changes after RC21

These changes require a new image. Do not assume the published RC21 includes them.

## Management

Use trusted Ethernet for setup. Set the root password immediately. The Argon first-login redirect only guides the browser to LuCI's password page. It cannot authorize requests or secure an untrusted LAN. Keep the system isolated until setup is complete.

The optional web terminal defaults off and requires a root password hash, resolved LAN device, origin checks and working uHTTPd TLS certificate and key. It always runs /bin/login. Arbitrary command and bind overrides are intentionally unsupported. To opt in on an installed development image, set ttyd.@ttyd[0].enabled to 1 and interface to @lan, commit ttyd and restart the service. Connect over HTTPS on the configured port (default 7681). Set enabled to 0 and restart to opt out. Verify TLS and LAN isolation before use.

## Provisioning and LTE

The first-boot script expects stock LAN and both primary APs. It refuses custom guest/STA layouts without the CeylonWRT marker. Back up foreign settings and migrate them manually. Successful earlier installations retain the marker. The upgrade updates the version, terminal TLS setting, old default serial devices and statistics selector. Back up settings before upgrading. Recover failed provisioning by correcting the logged cause and retrying. Partial UCI commits are possible before a later failure.

The supervisor samples link health every minute outside recovery windows. Two failures initiate bounded LTE-only repair. A 15-minute cooldown follows. An occasional saved-mask check delegates changes to the locked restore script. A valid lease does not guarantee internet traffic or LTE registration. Do not force a radio cycle based on latency, DNS alone or EDGE alone. Confirm renumbering, signal loss and disconnect handling on real equipment. Statistics use a USB interface regex. No additional external probes or package dependencies are required.

## Stable release procedure

The new workflow is restricted to 1.0.0 and the existing 25.12.6 source layout. Re-pin the target framework, baseline, feed mappings, source inputs and verifier if moving to another base. RC21 remains separately approved. Keep config/stable-inputs.json empty until actual evidence is available.

1. Build version 1.0.0 for the S12 PRO. Record the successful build_run_id, commit and package_count. Populate revisions with full openwrt, packages and luci hashes. Populate pins with independently verified SHA-256 values for every key in PINS in scripts/assemble-rc16-release-source.py. Verify the reviewed archive contains the correct source for every changed or added package.
2. Supply docs/STABLE_INVENTORY.md, docs/STABLE_BINARY_PROVENANCE.json and docs/STABLE_FILE_COMPARISON.json following the RC21 schemas. Assemble offline from the reviewed files using --candidate STABLE and record the independent manifest_sha256. Review all notices, the full bundle digest and physical acceptance before approval.
3. Run Assemble STABLE release source evidence. Compare the output with the independent local bundle. Record release_tag, source_run_id, reviewed_commit, source_bundle_sha256, review_evidence and approved status in config/release-clearance.json only after explicit maintainer review. Archive earlier records in Git history.
4. Run Controlled Draft Release with matching inputs. A pre-created draft must be empty, unpublished, pinned to the full stable commit and have prerelease=false. Never reuse a candidate's approvals, draft or tag. Independently verify uploaded files before a separate publication decision.
