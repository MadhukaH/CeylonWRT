# Factory first login | HOLD

For image c3d4ac286e860077c92a65dc67ff80b020a225e96d9ec7267393434e79ef4cce
the ROM root password field is empty. The default rpcd root login refers to the
system password and has broad read and write ACLs. The matched rpcd source
2026.10.04~d99f703e-r1, session.c, accepts an unset hash. The Argon redirect
runs in the browser. It cannot establish mandatory server-side enrollment.

The factory defaults disable ttyd. Its init script also requires a password hash.
HTTPS redirect, random device-local wireless credentials and LAN-only SSH are
separate controls. A settings-preserving upgrade cannot exercise fresh enrollment.

Before clearing the hold, verify on an isolated clean instance that privileged
management operations require enrollment, that a legitimate owner can complete
setup without a shared password, that credentials survive reboot and that the
terminal remains unavailable until configured. Record the exact tested image,
method and results here. No clean-device runtime pass has been established.

## Replacement candidate | verification pending

On an isolated trusted Ethernet LAN, open https://192.168.2.1/ directly
(or the configured static LAN IPv4 address). Verify the device certificate
before entering a unique 12-64 character printable ASCII password. The first
LAN client to finish setup owns the router. The nonce protects against
cross-site submissions, not another client on the same LAN. Do not attach
untrusted clients during setup. No shared initial password is embedded.

Only an empty root field selects the standalone TLS setup site. It has no
LuCI, ubus plugin or shell. rpcd, Dropbear and the console wait for a hash.
ttyd retains its own password guard. Locked accounts cannot enroll. Existing
hashed installations keep their UCI, password and console login policies.
After saving, enabled services start and uhttpd restarts. If interrupted,
reconnect using the saved password after the next normal boot.

The four modified startup scripts derive from the OpenWrt revision and hashes
in scripts/stage-first-login.py. Retain upstream notices and include these
sources and the patching script in corresponding source. Verify service denial,
TLS setup, persistence and normal authenticated access on isolated hardware
before clearance. Previous candidate evidence does not transfer.

## Isolated MIPS test

[Run 52491820637](https://github.com/MadhukaH/CeylonWRT/actions/runs/52491820637)
tested build 52360782599 using the extracted firmware in a network-isolated
container. Actual CGI, UCI and BusyBox passwd ran with a synthetic LAN record
and CGI variables. HTTP, invalid nonce, short password and replay were denied.
Valid enrollment changed the state to ready. The shadow digest survived
container restart. This does not test browser TLS, procd daemon transitions,
physical flash or a clean board boot. Keep the factory gate on hold.

## HTTPS transition test

[Run 52493415203](https://github.com/MadhukaH/CeylonWRT/actions/runs/52493415203)
used a disposable trusted TLS certificate. LuCI and ubus paths were
unavailable before enrollment. The client checked invalid nonce rejection,
saved a random password and confirmed replay denial. The enrollment endpoint
then disappeared, the regular HTTPS page linked to LuCI and ubus reported
the rpcd session object. The test used the real CGI and uhttpd with an
rc.common adapter replacing procd. It recorded the Dropbear request without
starting SSH. Full login, netifd and clean hardware boot remain untested here.
