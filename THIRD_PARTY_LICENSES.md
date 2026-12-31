# Third-party licenses and attribution

CeylonWRT builds on OpenWrt, LuCI, and independently licensed components.
Original project code is covered by [LICENSE](LICENSE). Upstream terms and
copyright notices remain applicable to their respective components.

The [RC14 package inventory](docs/RC14_LICENSE_INVENTORY.md) records declared
licenses and pinned source references for all 199 installed packages. The
[notice review](docs/RC14_NOTICE_REVIEW.md) identifies mixed and incomplete
notice evidence. See the [release review](docs/RC14_RELEASE_REVIEW.md) for
the current clearance status.

The [cgi-io notices](licenses/cgi-io-notices.txt) preserve its ISC and MIT
file notices. Its OpenWrt recipe declares GPL-2.0-or-later. The source-level
discrepancy and unmarked files remain under review.

The [MediaTek/Ralink firmware notice](licenses/MediaTek-Ralink-firmware.txt)
contains separate binary redistribution conditions for the included Wi-Fi
firmware. Include that notice with any permitted distribution.

Phase 72 open-source asset replacements include verbatim license texts in
`licenses/`:
- [X.Org font-misc-misc 1.1.3](licenses/Xorg-misc-misc-PD.txt) (Public Domain)
  for `librrd1` / `rrdtool1` bitmap fonts (`docs/RRDTOOL_FONTS.md`).
- [Lucide Icons 1.98.0](licenses/Lucide-ISC-MIT.txt) (ISC, with MIT for the
  Feather-derived subset) for `luci-theme-argon` SVG icons (`docs/ARGON_ICONS.md`).
- [GNOME mobile-broadband-provider-info 20261111](licenses/MBPI-PublicDomain.txt)
  (Public Domain Dedication) for `luci-app-3ginfo-lite` `mccmnc.dat`
  (`docs/THREEGINFO_MCCMNC.md`).
- [Google Sans OFL](licenses/GoogleSans-OFL.txt) and
  [Montserrat OFL](licenses/Montserrat-OFL.txt) (SIL OFL-1.1) for Argon offline
  typefaces (`docs/ARGON_FONTS.md`).

Available license texts are in [licenses](licenses/README.md). Source
archives and recipe snapshots retain upstream notices where present. See
[source availability](SOURCE_AVAILABILITY.md) for delivery and review details.
