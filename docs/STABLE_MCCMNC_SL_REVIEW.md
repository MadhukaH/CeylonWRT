# Sri Lankan MCC/MNC Database Review (Phase 73 — Read-Only Analysis)

- **Status:** Analysis Complete — **No production `mccmnc.dat` or LTE behavior modified in Phase 73**
- **Current Source in Phase 72 Candidate (`Run 52917964525`):**
  - Package: `luci-app-3ginfo-lite` (`1.0.76-r20250609`, SDK package)
  - Upstream data source: GNOME `mobile-broadband-provider-info` (`20261111`, **Public Domain**)
  - Generator: `scripts/generate-mccmnc-dat.py`
  - Generated entries: `833` international + Sri Lankan MCC/MNC rows (`5` Sri Lanka + `828` international, `0` legacy third-party rows; ROM SHA-256 `58a2b933c801c9c3b76373c0288f516bab78693a97b144de2fe6e1d00e001be9`)

## 1. Current Sri Lanka (`MCC 413`) Entries in Generated `mccmnc.dat`

From GNOME `mobile-broadband-provider-info` (`20261111`):

| MCC+MNC | Country (Field 2) | Operator Name (Field 3) | Current Real-World Status (Sri Lanka / TRCSL / ITU-T E.212) |
| :--- | :--- | :--- | :--- |
| `41301` | Sri Lanka | `Mobitel` | **Active** — SLT-Mobitel (Mobitel (Pvt) Ltd, GSM/3G/4G LTE mobile network). |
| `41302` | Sri Lanka | `Dialog GSM` | **Active (slightly dated suffix)** — Dialog Axiata PLC (GSM/3G/4G LTE mobile; commonly `Dialog`). |
| `41303` | Sri Lanka | `Tigo` | **OUTDATED BRAND NAME** — Celltel -> Tigo -> Etisalat Lanka (2009) -> **merged into Hutchison Telecommunications Lanka (Hutch)** in 2018–2019. Network still broadcasts/routes under Hutch (`41303` / `41308`). |
| `41305` | Sri Lanka | `Airtel` | **Active / Acquired** — Bharti Airtel Lanka (Pvt) Ltd; acquired by Dialog Axiata PLC in June 2024, SIMs/PLMN `41305` still active during integration. |
| `41308` | Sri Lanka | `Hutch` | **Active** — Hutchison Telecommunications Lanka (Pvt) Ltd. |

## 2. Official Sri Lankan `MCC 413` PLMNs Missing from GNOME MBPI (`20261111`)

Independent verification against ITU-T E.212 Operational Bulletin assignments and Telecommunications Regulatory Commission of Sri Lanka (TRCSL) fixed/mobile broadband allocations shows the following real-world Sri Lankan PLMNs are absent from GNOME MBPI `20261111`:

| MCC+MNC | Authoritative Operator Assignment | Relevance to ZLT S12 Pro (Home LTE Router) |
| :--- | :--- | :--- |
| `41304` | Lanka Bell (Pvt) Ltd (Fixed 4G LTE / TDD-LTE, historical/legacy) | Low (mostly legacy/suspended operations, still an official ITU-T E.212 code). |
| `41309` | Hutchison Telecommunications Lanka (Pvt) Ltd (`Hutch` — secondary MNC) | Medium (secondary Hutch allocation). |
| `41311` | **Dialog Broadband Networks (Pvt) Ltd (`Dialog 4G` / Home Broadband TDD-LTE)** | **HIGH** — Primary PLMN used by Dialog Home Broadband 4G LTE SIMs on fixed LTE routers (Band 40/38/etc.). |
| `41312` | **Sri Lanka Telecom PLC (`SLT 4G` / SLT-Mobitel Fixed 4G LTE)** | **HIGH** — Primary PLMN used by SLT Home 4G LTE SIMs on ZLT S12 Pro routers (Band 38/40/etc.). |

## 3. Exact Impact Analysis on `3ginfo-lite` (`3ginfo.sh` lines 314–389)

Inspection of `package/luci-app-3ginfo-lite/files/usr/share/3ginfo-lite/3ginfo.sh` confirms:

1. **Zero Impact on LTE Connectivity, Band Locking, NCM, DHCP, or Watchdog:**
   `mccmnc.dat` is **never** read by `netifd`, `comgt-ncm`, modem band persistence, CFUN handling, or the LTE watchdog. It is used strictly for cosmetic display in the LuCI 3ginfo-lite status JSON (`operator_name` and `country`).
2. **Operator Name Resolution Order (`3ginfo.sh` lines 328–383):**
   - `3ginfo.sh` first reads the live network name directly from the LT72-A modem via `AT+COPS=3,0` (`TCOPS`).
   - If `TCOPS` is a valid non-numeric alphanumeric string (e.g., `"Dialog"`, `"SLT 4G"`, `"Mobitel"`, `"Hutch"`), `3ginfo.sh` displays the modem's own live string directly (`COPS="$TCOPS"`).
   - `mccmnc.dat` Field 3 is used **only as a fallback** when the modem reports a numeric PLMN (e.g., `41303`, `41311`, `41312`) or when `AT+COPS=3,0` returns empty/numeric.
   - **Real risk of outdated `41303 Tigo`:** On a Hutch SIM still provisioned on legacy PLMN `41303`, if the modem reports numeric `41303`, LuCI will display `"Tigo"` (a brand defunct in Sri Lanka since 2009) instead of `"Hutch"`.
3. **Country (`LOC`) Resolution (`3ginfo.sh` lines 346–358):**
   - `3ginfo.sh` looks up `COPS_NUM` (`413xx`) in `mccmnc.dat` Field 2 to populate `LOC` (Country).
   - Because `41311` (Dialog Broadband) and `41312` (SLT 4G) are missing from GNOME MBPI `20261111`, a ZLT S12 Pro running on a Dialog Home Broadband (`41311`) or SLT Home 4G (`41312`) SIM currently gets `LOC="-"` (blank/dash country) instead of `"Sri Lanka"`, and gets numeric fallback if the modem ever reports numeric PLMN.

## 4. Licensing & Data-Rights Analysis of Proposed Correction

- **Facts vs. Database Rights:** Official ITU-T E.212 / TRCSL statutory network codes (`41301..41312`) and official operator corporate names are uncopyrightable public telecom identifier facts.
- **No Unlicensed Third-Party Database Copying:** Any Sri Lanka overlay must be authored strictly from public ITU-T E.212 / TRCSL factual records (never copied from proprietary MCC/MNC tables or the removed `4IceG` `mccmnc.dat`), and stored as a small, transparent, first-party JSON/table inside `scripts/generate-mccmnc-dat.py` (under CeylonWRT's `GPL-2.0-only` license) merged deterministically on top of Public Domain GNOME `mobile-broadband-provider-info`.
- **International Support Preserved:** All `828` non-Sri Lankan rows from GNOME MBPI `20261111` remain 100% untouched.

## 5. Proposed Correction Table (Pending Owner Approval — Not Yet Applied)

| MCC+MNC | Proposed Field 2 (Country) | Proposed Field 3 (Operator) | Change Type |
| :--- | :--- | :--- | :--- |
| `41301` | `Sri Lanka` | `SLT-Mobitel` (or keep `Mobitel`) | Optional naming refresh |
| `41302` | `Sri Lanka` | `Dialog` (or keep `Dialog GSM`) | Optional naming refresh |
| `41303` | `Sri Lanka` | `Hutch` (formerly Etisalat/Tigo) | **Recommended Fix** (removes defunct `Tigo` brand) |
| `41304` | `Sri Lanka` | `Lanka Bell` | Optional ITU-T E.212 completeness |
| `41305` | `Sri Lanka` | `Airtel` | Keep (still active PLMN under Dialog Axiata) |
| `41308` | `Sri Lanka` | `Hutch` | Keep |
| `41309` | `Sri Lanka` | `Hutch` | Recommended ITU-T E.212 completeness |
| `41311` | `Sri Lanka` | `Dialog 4G` | **Strongly Recommended** (Home LTE Broadband SIMs) |
| `41312` | `Sri Lanka` | `SLT 4G` | **Strongly Recommended** (SLT Home 4G LTE SIMs) |

## 6. Owner Decision Required Before Any Implementation

1. **Option A (Recommended if another build occurs before Stable):** Approve applying the factual ITU-T E.212 / TRCSL Sri Lanka overlay (`41303 -> Hutch`, adding `41304`, `41309`, `41311 Dialog 4G`, `41312 SLT 4G`) inside `scripts/generate-mccmnc-dat.py` during the next firmware build (e.g., if `cgi-io` Option 2 also requires a rebuild).
2. **Option B (Defer to v1.0.1):** Keep the current pure GNOME MBPI `20261111` output in `v1.0.0` to avoid triggering an extra firmware rebuild solely for cosmetic country/fallback strings (since live `AT+COPS=3,0` already displays operator names and LTE operation is unaffected).
