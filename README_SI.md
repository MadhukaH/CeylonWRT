# CeylonWRT — Home LTE Edition (සිංහල මාර්ගෝපදේශය)

**Smarter Connectivity. Open Possibilities.**

> **ව්‍යාපෘති තත්ත්වය: Pre-release — `v1.0.0-rc14` ප්‍රකාශයට පත් කර ඇත; ස්ථායී (stable) `v1.0.0` තවමත් නිකුත් කර නොමැත**
> [`v1.0.0-rc14`](https://github.com/MadhukaH/CeylonWRT/releases/tag/v1.0.0-rc14) යනු GitHub හි පොදු **Pre-release** එකකි. භෞතික රවුටරයේ පිළිගැනීමේ පරීක්ෂණ (factory reset, cold boot, සජීවී LTE, LED, පළමු HTTPS ආරම්භය) තවමත් අවසන් කර නොමැත. Flash කිරීමට පෙර `SHA256SUMS` සත්‍යාපනය කර [INSTALLATION.md](INSTALLATION.md) කියවන්න; නිෂ්පාදන රවුටරයකට පරීක්ෂා නොකළ firmware flash නොකරන්න.

[English Version (README.md)](README.md)

---

## හැඳින්වීම

**CeylonWRT – Home LTE Edition** යනු **TOZED ZLT S12 PRO** (`ramips/mt7621`) රවුටරය සඳහා දෛනික ගෘහස්ථ LTE අන්තර්ජාල භාවිතය ඉලක්ක කර ගනිමින් නිර්මාණය කරන ස්වාධීන, සැහැල්ලු, විවෘත මූලාශ්‍ර (open-source) OpenWrt firmware ව්‍යාපෘතියකි.

සාමාන්‍යයෙන් `/overlay` තුළ ස්ථාපනය කරන පැකේජ සහ ස්ක්‍රිප්ට් factory reset කිරීමකින් පසු මැකී යයි. CeylonWRT හි සියලුම මූලික පහසුකම් — LuCI Argon අතුරුමුහුණත, LTE modem මෙවලම්, band-lock ප්‍රතිසාධනය, ස්වයංක්‍රීය LTE recovery, smart LED පාලනය සහ සැහැල්ලු පද්ධති නිරීක්ෂණය — ස්ථිර SquashFS (`/rom`) තුළටම ඇතුළත් කිරීමට සැලසුම් කර ඇත.

මෙම ව්‍යාපෘතිය නිල OpenWrt සහ පොදු open-source මූලාශ්‍රවලින් සම්පූර්ණයෙන්ම ස්වාධීනව build කළ හැකි අතර, කිසිදු පෞද්ගලික GitHub token එකක්, දැන්වීම්, හෝ අනවසර telemetry අඩංගු නොවේ.

## සහාය දක්වන දෘඩාංග (Supported Hardware)

| විස්තරය | පිරිවිතරය |
|---|---|
| **රවුටරය** | TOZED ZLT S12 PRO (`tozed,zlt-s12-pro`) |
| **ප්ලැට්ෆෝමය** | `ramips/mt7621` (`mipsel_24kc`, MT7621A 2C/4T) |
| **RAM / Flash** | 256 MiB DDR3 RAM / 16 MiB SPI NOR (`16,064 KiB` firmware කොටස) |
| **Wi-Fi / Ethernet** | MT7530 4-port DSA switch, MT7603E (2.4 GHz), MT7612E (5 GHz) |
| **LTE මොඩමය** | TOZED LT72-A (Unisoc SL8563, USB `1782:4055`, CDC NCM) |
| **ඉලක්කගත OpenWrt අනුවාදය** | **OpenWrt `25.12.6`** (Linux `6.12.112`, `apk`) |

## ප්‍රධාන පහසුකම්

- **පරිශීලක අතුරුමුහුණත:** Argon Theme (`v3.2.2`), Argon Settings, LuCI Dashboard සහ LAN සඳහා පමණක් සීමා කළ Web Terminal (`ttyd`).
- **LTE මොඩම් පාලනය:** `3ginfo-lite` සංඥා තොරතුරු, AT Commands Terminal, සහ `modemband` මඟින් `B3` (1800 MHz), `B8` (900 MHz), `B40` (2300 MHz) තේරීම.
- **ස්වයංක්‍රීය ප්‍රතිසාධනය (Cold-Boot Recovery):** විදුලිය විසන්ධි වී නැවත ක්‍රියාත්මක වූ පසු USB enumeration ප්‍රමාදය හඳුනාගෙන LAN/Wi-Fi විසන්ධි නොකර `LTE` සබඳතාව සහ band සැකසුම් නැවත ස්ථාපනය කිරීම.
- **Smart LED පාලනය:** 2.4 GHz හෝ 5 GHz AP ක්‍රියාත්මක විට Wi-Fi LED පාලනය සහ `CSQ=99` දෝෂය විසඳන RSRP fallback සහිත 5-bar LTE සංඥා LED පාලනය.
- **සැහැල්ලු පද්ධති නිරීක්ෂණය:** Flash මතකයට නොලියන RAM-only (`/tmp/rrd`) `collectd` සංඛ්‍යාලේඛන (CPU, RAM, LAN/LTE Traffic, Load, Uptime).

## පළමු ආරම්භක ආරක්ෂාව සහ මූලික සැකසුම් (First-Boot Security)

- **කළමනාකරණ IP ලිපිනය:** `192.168.2.1` (Ethernet කේබලයක් හරහා සම්බන්ධ වන්න).
- **පරිපාලක මුරපදය (Root Password):** පොදු මුරපදයක් ඇතුළත් කර නොමැත. පළමු පිවිසුමේදීම ශක්තිමත් පෞද්ගලික මුරපදයක් සකසන්න.
- **Wi-Fi ආරක්ෂාව:** පළමු ආරම්භයේදී සහ factory reset පසු `CeylonWRT_2.4G` හා `CeylonWRT_5G` සක්‍රිය වේ. එක් එක් router එකට වෙනම WPA2-PSK මුරපදයක් ජනනය වේ. Ethernet හරහා LuCI හි **Network → Wireless** වෙතින් එය බලන්න හෝ වෙනස් කරන්න.
- **කලාපය සහ වේලාව:** ශ්‍රී ලංකාව (`LK` / `Asia/Colombo`), WPS අක්‍රියයි.
- **LTE සැකසුම:** ප්‍රධාන අන්තර්ජාල සබඳතාව ලෙස `LTE` (metric `2`) ස්වයංක්‍රීයව සකස් වේ.

## Factory Reset ක්‍රියාකාරිත්වය

Factory reset කිරීමේදී පරිශීලක මුරපද සහ පෞද්ගලික සැකසුම් මැකී ගොස් CeylonWRT මූලික ආරක්ෂිත සැකසුම් නැවත ක්‍රියාත්මක වන අතර, ස්ථිර `/rom` තුළ අඩංගු සියලුම built-in පහසුකම් ආරක්ෂා වීමට සැලසුම් කර ඇත. *(භෞතික රවුටරයේ factory-reset පරීක්ෂණය ඉදිරි Phase H හිදී සිදු කෙරේ.)*

## Build කිරීම සහ Recovery

- **GitHub Actions හා Linux CLI Build:** [BUILDING.md](BUILDING.md) බලන්න.
- **ස්ථාපන මාර්ගෝපදේශය:** [INSTALLATION.md](INSTALLATION.md) බලන්න.
- **Recovery මාර්ගෝපදේශය:** [RECOVERY.md](RECOVERY.md) බලන්න.

## වැදගත් අනතුරු ඇඟවීම (Flashing Warning)

> **අවවාදයයි:** රවුටරයට firmware flash කිරීම අවදානම් සහගත ක්‍රියාවලියකි. Flash වන අතරතුර විදුලිය විසන්ධි නොකරන්න. කිසිවිටෙකත් `SHA256SUMS` සහ `sysupgrade -T` පරීක්ෂාවකින් තොරව හෝ force-flash (`-F`) භාවිතයෙන් firmware ස්ථාපනය නොකරන්න. Bootloader (`mtd0`) සහ `factory` (`mtd3`) කොටස් වෙනස් නොකරන්න.

## දන්නා සීමාවන් සහ බලපත්‍රය (Limitations & Licensing)

- `25.12.6` firmware (`v1.0.0-rc14`) cloud build කර Pre-release ලෙස ප්‍රකාශයට පත් කර ඇත; නමුත් භෞතික දෘඩාංග පිළිගැනීමේ පරීක්ෂණ (Phase G/H) තවම අවසන් කර නොමැත.
- UART/TFTP භෞතික recovery ක්‍රියාවලිය තවමත් පරීක්ෂා කර නොමැත (`NOT TESTED`).
- CeylonWRT මුල් කේතය **GPL-2.0-only** ([LICENSE](LICENSE)) යටතේ බලපත්‍රගත කර ඇත. තෙවන පාර්ශවීය බලපත්‍ර තොරතුරු සඳහා [THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md) සහ [SOURCE_AVAILABILITY.md](SOURCE_AVAILABILITY.md) බලන්න.
- GitHub ව්‍යාපෘතිය: https://github.com/MadhukaH/CeylonWRT
