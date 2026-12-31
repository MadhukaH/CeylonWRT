#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-only
"""Generate verifiable Public Domain mccmnc.dat for luci-app-3ginfo-lite.

Input:
  GNOME / freedesktop.org mobile-broadband-provider-info 20261111
  Commit: 31d5240cc4712f615813aa2bb550244079a61f13
  URL: https://gitlab.gnome.org/GNOME/mobile-broadband-provider-info/-/archive/20261111/mobile-broadband-provider-info-20261111.tar.gz
  License: Public Domain Dedication (COPYING)

Outputs:
  branding/3ginfo/mccmnc.dat
  licenses/MBPI-PublicDomain.txt
"""
import hashlib
from pathlib import Path
import sys
import tarfile
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
TARBALL_SHA256 = "9b9987ba6d1cafb7fece86ee5b500a74fe093436878c201ee1f8a8909ff9ec01"

# First-party factual Sri Lanka (MCC 413) PLMN display overlay verified against
# ITU-T Recommendation E.212 and TRCSL operator assignments (Phase 74A):
#   41301: Mobitel (Pvt) Ltd (SLT-Mobitel mobile, active)
#   41302: Dialog Axiata PLC (mobile 4G/LTE, active; refreshed from "Dialog GSM")
#   41303: Hutchison Telecommunications Lanka (merged legacy Celltel/Tigo/Etisalat PLMN, active)
#   41304: Lanka Bell Ltd (official ITU-T E.212 assignment; historical/legacy fixed wireless)
#   41305: Bharti Airtel Lanka (acquired by Dialog Axiata in 2024; active PLMN)
#   41308: Hutchison Telecommunications Lanka (primary active Hutch PLMN)
#   41309: Hutchison Telecommunications Lanka (secondary ITU-T E.212 Hutch PLMN)
#   41311: Dialog Broadband Networks (Pvt) Ltd (active Home LTE Broadband)
#   41312: Sri Lanka Telecom PLC (SLT-Mobitel active Home 4G LTE Broadband)
SRI_LANKA_PLMN_OVERLAY = {
    "41301": ("Sri Lanka", "Mobitel"),
    "41302": ("Sri Lanka", "Dialog"),
    "41303": ("Sri Lanka", "Hutch"),
    "41304": ("Sri Lanka", "Lanka Bell"),
    "41305": ("Sri Lanka", "Airtel"),
    "41308": ("Sri Lanka", "Hutch"),
    "41309": ("Sri Lanka", "Hutch"),
    "41311": ("Sri Lanka", "Dialog 4G"),
    "41312": ("Sri Lanka", "SLT 4G"),
}

# Standard factual ISO 3166-1 alpha-2 country names for the country codes present in MBPI
ISO_COUNTRIES = {
    "ad": "Andorra", "ae": "United Arab Emirates", "af": "Afghanistan", "ag": "Antigua and Barbuda",
    "ai": "Anguilla", "al": "Albania", "am": "Armenia", "ao": "Angola", "ar": "Argentina",
    "at": "Austria", "au": "Australia", "aw": "Aruba", "az": "Azerbaijan", "ba": "Bosnia and Herzegovina",
    "bb": "Barbados", "bd": "Bangladesh", "be": "Belgium", "bf": "Burkina Faso", "bg": "Bulgaria",
    "bh": "Bahrain", "bi": "Burundi", "bj": "Benin", "bm": "Bermuda", "bn": "Brunei",
    "bo": "Bolivia", "bq": "Caribbean Netherlands", "br": "Brazil", "bs": "Bahamas", "bt": "Bhutan",
    "bw": "Botswana", "by": "Belarus", "bz": "Belize", "ca": "Canada", "cd": "Democratic Republic of the Congo",
    "cf": "Central African Republic", "cg": "Republic of the Congo", "ch": "Switzerland", "ci": "Ivory Coast",
    "cl": "Chile", "cm": "Cameroon", "cn": "China", "co": "Colombia", "cr": "Costa Rica",
    "cu": "Cuba", "cv": "Cape Verde", "cw": "Curacao", "cy": "Cyprus", "cz": "Czech Republic",
    "de": "Germany", "dj": "Djibouti", "dk": "Denmark", "dm": "Dominica", "do": "Dominican Republic",
    "dz": "Algeria", "ec": "Ecuador", "ee": "Estonia", "eg": "Egypt", "er": "Eritrea",
    "es": "Spain", "et": "Ethiopia", "fi": "Finland", "fj": "Fiji", "fo": "Faroe Islands",
    "fr": "France", "ga": "Gabon", "gb": "United Kingdom", "gd": "Grenada", "ge": "Georgia",
    "gf": "French Guiana", "gg": "Guernsey", "gh": "Ghana", "gi": "Gibraltar", "gl": "Greenland",
    "gm": "Gambia", "gn": "Guinea", "gp": "Guadeloupe", "gq": "Equatorial Guinea", "gr": "Greece",
    "gt": "Guatemala", "gu": "Guam", "gw": "Guinea-Bissau", "gy": "Guyana", "hk": "Hong Kong",
    "hn": "Honduras", "hr": "Croatia", "ht": "Haiti", "hu": "Hungary", "id": "Indonesia",
    "ie": "Ireland", "il": "Israel", "im": "Isle of Man", "in": "India", "iq": "Iraq",
    "ir": "Iran", "is": "Iceland", "it": "Italy", "je": "Jersey", "jm": "Jamaica",
    "jo": "Jordan", "jp": "Japan", "ke": "Kenya", "kg": "Kyrgyzstan", "kh": "Cambodia",
    "ki": "Kiribati", "km": "Comoros", "kn": "Saint Kitts and Nevis", "kp": "North Korea",
    "kr": "South Korea", "kw": "Kuwait", "ky": "Cayman Islands", "kz": "Kazakhstan", "la": "Laos",
    "lb": "Lebanon", "lc": "Saint Lucia", "li": "Liechtenstein", "lk": "Sri Lanka", "lr": "Liberia",
    "ls": "Lesotho", "lt": "Lithuania", "lu": "Luxembourg", "lv": "Latvia", "ly": "Libya",
    "ma": "Morocco", "mc": "Monaco", "md": "Moldova", "me": "Montenegro", "mg": "Madagascar",
    "mk": "North Macedonia", "ml": "Mali", "mm": "Myanmar", "mn": "Mongolia", "mo": "Macau",
    "mq": "Martinique", "mr": "Mauritania", "ms": "Montserrat", "mt": "Malta", "mu": "Mauritius",
    "mv": "Maldives", "mw": "Malawi", "mx": "Mexico", "my": "Malaysia", "mz": "Mozambique",
    "na": "Namibia", "nc": "New Caledonia", "ne": "Niger", "ng": "Nigeria", "ni": "Nicaragua",
    "nl": "Netherlands", "no": "Norway", "np": "Nepal", "nz": "New Zealand", "om": "Oman",
    "pa": "Panama", "pe": "Peru", "pf": "French Polynesia", "pg": "Papua New Guinea", "ph": "Philippines",
    "pk": "Pakistan", "pl": "Poland", "pr": "Puerto Rico", "ps": "Palestine", "pt": "Portugal",
    "pw": "Palau", "py": "Paraguay", "qa": "Qatar", "re": "Reunion", "ro": "Romania",
    "rs": "Serbia", "ru": "Russia", "rw": "Rwanda", "sa": "Saudi Arabia", "sb": "Solomon Islands",
    "sc": "Seychelles", "sd": "Sudan", "se": "Sweden", "sg": "Singapore", "si": "Slovenia",
    "sk": "Slovakia", "sl": "Sierra Leone", "sm": "San Marino", "sn": "Senegal", "so": "Somalia",
    "sr": "Suriname", "ss": "South Sudan", "st": "Sao Tome and Principe", "sv": "El Salvador",
    "sx": "Sint Maarten", "sy": "Syria", "sz": "Eswatini", "tc": "Turks and Caicos Islands",
    "td": "Chad", "tg": "Togo", "th": "Thailand", "tj": "Tajikistan", "tl": "Timor-Leste",
    "tm": "Turkmenistan", "tn": "Tunisia", "to": "Tonga", "tr": "Turkey", "tt": "Trinidad and Tobago",
    "tv": "Tuvalu", "tw": "Taiwan", "tz": "Tanzania", "ua": "Ukraine", "ug": "Uganda",
    "us": "United States", "uy": "Uruguay", "uz": "Uzbekistan", "vc": "Saint Vincent and the Grenadines",
    "ve": "Venezuela", "vg": "British Virgin Islands", "vi": "U.S. Virgin Islands", "vn": "Vietnam",
    "vu": "Vanuatu", "ws": "Samoa", "xk": "Kosovo", "ye": "Yemen", "yt": "Mayotte",
    "za": "South Africa", "zm": "Zambia", "zw": "Zimbabwe",
}


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def clean_field(value: str) -> str:
    return " ".join(value.replace(";", ",").replace("\r", " ").replace("\n", " ").split())


def generate(tarball: Path) -> None:
    raw = tarball.read_bytes()
    actual = sha256_bytes(raw)
    if actual != TARBALL_SHA256:
        raise ValueError(f"mobile-broadband-provider-info tarball SHA-256 mismatch: {actual}")

    entries: dict[str, tuple[str, str]] = {}
    with tarfile.open(tarball, "r:gz") as tf:
        copying_member = next(m for m in tf if m.name.endswith("/COPYING"))
        copying_bytes = tf.extractfile(copying_member).read().replace(b"\r\n", b"\n")
        if b"THIS WORK IS IN PUBLIC DOMAIN" not in copying_bytes:
            raise ValueError("Unexpected MBPI COPYING text")

        xml_member = next(m for m in tf if m.name.endswith("/serviceproviders.xml"))
        root = ET.fromstring(tf.extractfile(xml_member).read())

        for country in root.findall("country"):
            code = country.attrib.get("code", "").strip().lower()
            country_name = ISO_COUNTRIES.get(code)
            if not country_name:
                raise ValueError(f"Unmapped ISO country code in MBPI: {code!r}")
            for provider in country.findall("provider"):
                # Prefer primary (non-MVNO) operator name when multiple providers share one MCC/MNC
                is_primary = provider.attrib.get("primary", "").lower() == "true"
                pname = clean_field(provider.findtext("name") or "")
                if not pname:
                    continue
                for gsm in provider.findall("gsm"):
                    for nid in gsm.findall("network-id"):
                        mcc = nid.attrib.get("mcc", "").strip()
                        mnc = nid.attrib.get("mnc", "").strip()
                        if not (mcc.isdigit() and mnc.isdigit() and len(mcc) == 3 and len(mnc) in (2, 3)):
                            continue
                        key = f"{mcc}{mnc}"
                        if key not in entries or is_primary:
                            entries[key] = (country_name, pname)

    # Apply first-party ITU-T E.212 / TRCSL Sri Lanka display overlay (preserving all international entries)
    for key, pair in SRI_LANKA_PLMN_OVERLAY.items():
        entries[key] = pair

    # Sort deterministically by (country, mcc+mnc)
    lines = [
        f"{key};{country};{operator}"
        for key, (country, operator) in sorted(entries.items(), key=lambda kv: (kv[1][0], kv[0]))
    ]
    output_bytes = ("\n".join(lines) + "\n").encode("utf-8")

    out_path = ROOT / "branding/3ginfo/mccmnc.dat"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_bytes(output_bytes)

    lic_path = ROOT / "licenses/MBPI-PublicDomain.txt"
    header = (
        "GNOME / freedesktop.org mobile-broadband-provider-info (20261111)\n"
        "Commit: 31d5240cc4712f615813aa2bb550244079a61f13\n"
        "Source: https://gitlab.gnome.org/GNOME/mobile-broadband-provider-info/-/archive/20261111/"
        "mobile-broadband-provider-info-20261111.tar.gz\n"
        f"SHA-256: {TARBALL_SHA256}\n\n"
    ).encode("utf-8")
    lic_path.write_bytes(header + copying_bytes)

    lk_rows = [l for l in lines if l.startswith("413")]
    print(f"Wrote {out_path} ({len(lines)} entries, {len(output_bytes)} bytes, sha256={sha256_bytes(output_bytes)})")
    print(f"Wrote {lic_path} (sha256={sha256_bytes(lic_path.read_bytes())})")
    print("Sri Lanka entries:", lk_rows)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit("Usage: generate-3ginfo-mccmnc.py path/to/mbpi-20261111.tar.gz")
    generate(Path(sys.argv[1]))
