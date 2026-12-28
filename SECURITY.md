# Security Policy

## Supported Versions

CeylonWRT â€“ Home LTE Edition is currently distributed as a **Pre-release** (`v1.0.0-rc14`); a stable `v1.0.0` has not been released. Security updates will track actively supported OpenWrt stable releases (currently targeting **OpenWrt 25.12.7**). End-of-life OpenWrt branches such as `24.10.x` are not used for production releases.

## Built-In Security Guarantees

- **No Shared Passwords:** Firmware never ships with hardcoded root or Wi-Fi passwords.
- **Protected First-Boot Wi-Fi:** Both APs start enabled with a device-local random WPA2-PSK AES/CCMP passphrase. The same passphrase is used for both bands and is regenerated after a factory reset. Change it under **Network â†’ Wireless** if desired.
- **LAN-Only Management:** Dropbear SSH, `ttyd`, and LuCI are protected from WAN exposure via `firewall4` (`input=REJECT`, `forward=REJECT`).
- **Web Management:** First-boot defaults request HTTPS redirection. A self-signed certificate is generated on the device. Verify certificate generation and WAN isolation during hardware testing.
- **Verified Inputs:** Official OpenWrt archives and third-party packages are pinned by exact SHA-256 digests and verified before build.
- **Hardware Partition Protection:** Bootloader and `factory` calibration partitions remain read-only.

## Reporting a Vulnerability

**Do NOT open a public GitHub issue for undisclosed security vulnerabilities.**

Please report security concerns privately using GitHub **Private Vulnerability Reporting** (Security Advisories) at:
https://github.com/MadhukaH/CeylonWRT/security/advisories

Include:
- Affected component, script, or workflow file.
- Steps to reproduce or proof-of-concept details (redacting any personal credentials, IMEI, or MAC addresses).
- Proposed mitigation if available.

Maintainers aim to acknowledge valid reports within 7 days and coordinate a fix before public disclosure.
