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
