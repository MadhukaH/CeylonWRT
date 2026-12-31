# Argon Theme SVG Icon Remediation

All 26 SVG icons previously exported from the legacy `argon.woff2` webfont in
`jerrykuku/luci-theme-argon` (`435760b1b4ae223a56acb6814718271e82d12964`) are
replaced deterministically during SDK packaging (`scripts/stage-argon-icons.py`)
with verified open-source SVGs from Lucide Icons.

## Provenance and License

- **Replacement Source:** `lucide-static@1.98.0`
- **Source URL:** `https://registry.npmjs.org/lucide-static/-/lucide-static-1.98.0.tgz`
- **Archive SHA-256:** `1a9a1321e3653a2638814ca49aaa6923479e37f2f39aa02c7515b06e63d9ad26`
- **License:** ISC License (`Copyright (c) 2026 Lucide Icons and Contributors`)
  with MIT License for the Feather-derived icon subset (`Copyright (c) 2013-present Cole Bemis`).
  Full verbatim text is archived at `licenses/Lucide-ISC-MIT.txt` and installed in
  `/www/luci-static/argon/icon/Lucide-LICENSE.txt`.

## Preserved Assets

- Offline SIL OFL-1.1 typefaces `CeylonText.woff2` and `CeylonDisplay.woff2`
  plus `GoogleSans-OFL.txt` and `Montserrat-OFL.txt` (`docs/ARGON_FONTS.md`).
- Upstream Argon Apache-2.0 24x24 original SVGs: `chevron-down.svg`,
  `chevron-right.svg`, `copy.svg`, and `download.svg`.
- Existing CSS `mask` / `-webkit-mask` coloring, light/dark modes, sidebar and
  dashboard layout, login screen, and CeylonWRT branding.

## Reproduction

```bash
python3 scripts/generate-argon-icons.py /path/to/lucide-static-1.98.0.tgz
```
