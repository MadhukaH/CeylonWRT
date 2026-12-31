# luci-app-3ginfo-lite MCC/MNC Database & JS Source Trace

## MCC/MNC Database Replacement

The upstream `root/usr/share/3ginfo-lite/mccmnc.dat` file lacked documented
database provenance or license terms. During SDK staging
(`scripts/stage-3ginfo-mccmnc.py`), it is hash-verified and replaced with a
deterministic `MCCMNC;Country;Operator` table generated strictly from GNOME /
freedesktop.org `mobile-broadband-provider-info`.

- **Source:** `mobile-broadband-provider-info` tag `20261111` (`31d5240cc4712f615813aa2bb550244079a61f13`)
- **URL:** `https://gitlab.gnome.org/GNOME/mobile-broadband-provider-info/-/archive/20261111/mobile-broadband-provider-info-20261111.tar.gz`
- **Archive SHA-256:** `9b9987ba6d1cafb7fece86ee5b500a74fe093436878c201ee1f8a8909ff9ec01`
- **License:** Public Domain Dedication (`COPYING` archived verbatim at
  `licenses/MBPI-PublicDomain.txt` and installed at
  `/usr/share/3ginfo-lite/MCCMNC-LICENSE.txt`).
- **Coverage:** 833 unique MCC/MNC pairs across 157 countries, including Sri
  Lanka (`41301` Mobitel, `41302` Dialog GSM, `41303` Tigo, `41305` Airtel,
  `41308` Hutch). Zero fabricated entries are added.

## `3gdetail.js` Source & Modification Trace

Independent comparison of the SDK source (`060026c1c7f25876e930638ab82f4e8fa85112f4`,
`1,214` lines, `35,319` bytes, explicit GPL-3.0 header by Rafał Wabik) against the
installed ROM file (`1,214` lines, `35,388` bytes) confirms that `3gdetail.js` is
**not minified** at build time. The sole delta is the 3-occurrence optional
`modemdefine` hardening applied in `scripts/apply-patches.sh`
(`uci.load('modemdefine')` -> `L.resolveDefault(uci.load('modemdefine'),null)`).

## Reproduction

```bash
python3 scripts/generate-3ginfo-mccmnc.py /path/to/mobile-broadband-provider-info-20261111.tar.gz
```
