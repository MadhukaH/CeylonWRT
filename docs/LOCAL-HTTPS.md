# Local HTTPS on Windows

OpenWrt generates a self-signed HTTPS certificate on first boot. Browsers may warn because the certificate is untrusted and its name does not match the router address.

## After an upgrade

Inspect the certificate presented by the router before entering credentials. Check both the issuer and the subject alternative names. For access by IP, the actual LAN IP must appear as an IP entry. A DNS entry for OpenWrt alone cannot match it. A retained certificate can survive an upgrade. Compare its fingerprint through a trusted local channel before replacing it or changing trust settings.

## Generate a device-specific certificate

On a trusted Windows PC with PowerShell 7.2 or later, run from the repository:

```powershell
./scripts/new-local-https.ps1 -Address 192.168.2.1
```

The script creates a new directory under `%LOCALAPPDATA%\CeylonWRT\https` with a restricted access list. It produces a public `ca.cer`, a PEM `server.crt`, a private `server.key`, and `metadata.json` containing fingerprints and expiry. The CA signing key exists only in memory and is discarded after issuance. The server certificate contains the specified IP address as a subject alternative name and expires after 365 days.

Transfer only `server.crt` and `server.key` to the intended router over an authenticated, host-key-verified SSH connection. Configure the router's `uhttpd` certificate and key paths to point to the installed files, restrict the key to root, and retain the previous configuration for recovery. Verify the served certificate and HTTPS access before removing the recovery configuration. Add the installed paths to `/etc/sysupgrade.conf` if they should survive a settings-preserving upgrade. Such backups contain the private server key and must be protected. Never include private keys in a firmware image or commit them to Git.

## Trust the public CA

After independently verifying the router and the CA fingerprint, import the public `ca.cer` into the Windows **Current User** trusted root store. This changes trust for applications using that store. Use the certificate manager or:

```powershell
Import-Certificate -FilePath ./ca.cer -CertStoreLocation Cert:\CurrentUser\Root
```

Compare the SHA-256 fingerprint with `metadata.json` before importing. Other devices require their own trust setup. Some browsers use separate trust stores. Remove the imported CA from the current-user root store when it is no longer needed. Keep a copy of its thumbprint to identify it precisely.

The CA key is not retained, so renewal requires generating a new set and replacing the trusted CA. Delete the local `server.key` after verified installation if it is no longer needed. File deletion does not guarantee secure erasure on all storage.
