# TechDisk WRT — Branding Architecture (Planned for Phase D)

This directory holds the architecture and future visual assets for original **TechDisk WRT** branding. Final visual assets will be created in **Phase D**.

## Brand Identity

- **Project Name:** TechDisk WRT
- **Edition:** Home LTE Edition
- **Version:** `1.0.0`
- **Developer / Maintainer:** TechDisk
- **Tagline:** *Smarter Connectivity. Open Possibilities.*
- **Repository:** https://github.com/MadhukaH/TechDisk-WRT

## Planned Phase D Deliverables

- Original locally hosted SVG logo and favicon (no raster wallpaper bloat, target `< 25 KiB` total).
- Custom LuCI Argon light/dark color tokens and clean login/sidebar styling.
- Responsive mobile-friendly dashboard polish.
- Custom `/etc/banner` SSH login banner displaying TechDisk WRT edition while preserving genuine OpenWrt release, kernel version, and hardware board details.
- Dedicated LuCI **About TechDisk WRT** view listing firmware metadata, repository link, and upstream open-source attributions.

## Strict Constraints

- **100% Offline-Functional:** Zero remote fonts, zero external CDN links, zero remote wallpaper fetches.
- **Zero Telemetry / Ads:** No analytics, tracking beacons, advertising, or hidden activation services.
- **Honest Attribution:** Must never imply official endorsement by OpenWrt, TOZED, DiluWRT, or any telecommunications provider.
