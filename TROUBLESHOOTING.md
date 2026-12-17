# Troubleshooting Guide

## No Wi-Fi Visible After First Boot or Factory Reset
**Expected Behavior:** For first-boot security, both `CeylonWRT_2.4G` and `CeylonWRT_5G` APs start **disabled** until you connect via Ethernet (`192.168.2.1`), set a root password, and configure private WPA2-PSK AES/CCMP passphrases under **Network → Wireless**.

## LTE Interface Down Right After Cold Power-Cycle
The internal TOZED LT72-A (`1782:4055`) modem typically takes ~20 seconds to complete USB enumeration after a cold boot.
- `modemband-restore` (`START=92`) and `modem-watchdog` (`START=93`) wait for enumeration and perform up to 3 targeted recoveries of `LTE` without disrupting LAN or Wi-Fi.
- Inspect logs via SSH or LuCI System Log:
  ```sh
  logread | grep -E 'modemband-restore|modem-watchdog|cdc_ncm|option'
  ```

## SIM Inserted, LTE Interface UP, But No Internet Access
- Verify `AT+CPIN?` reports `+CPIN: READY` and `AT+CEREG?` reports registration (`1` or `5`).
- Check APN configuration under **Network → Interfaces → LTE** and confirm your SIM has an active data plan.
- Note: An exhausted SIM data quota will **not** trigger modem reset loops by design.

## Band Selection Not Applying
- LT72-A officially supports `B3`, `B8`, and `B40`. Invalid or empty selections are safely rejected to prevent an all-zero band mask (`AT+SPLBAND=1,0,0,0,0,0`).
- Verify via CLI:
  ```sh
  modemband.sh getbands
  uci get modemband.@modemband[0].saved_bands
  ```

## LuCI Menus Missing After Manual Package Changes
Clear hashed LuCI caches and reload `rpcd`, then perform a hard browser refresh (clears `sessionStorage['luci-session-store']`):
```sh
rm -f /tmp/luci-indexcache*
/etc/init.d/rpcd restart
```
