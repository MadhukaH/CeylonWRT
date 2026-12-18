# CeylonWRT — Development Roadmap

| Phase | Milestone | Status |
|---|---|---|
| **Phase A** | Hardware, Flash Layout, Modem & Firmware Technical Audit | **Complete** |
| **Phase B** | Open-Source Architecture, OpenWrt `25.12.6` Research, Package Compatibility, Scripts, Patches & GitHub Actions Preparation | **Complete (Pending Review)** |
| **Phase C** | Sanitized Public GitHub Publication & First Controlled Cloud Firmware Build (`ubuntu-24.04`) | Complete |
| **Phase D** | Original CeylonWRT Visual Branding & Offline Professional UI (SVG Logo, Favicon, About Page, SSH Banner) | Implemented |
| **Phase E** | Complete Custom Firmware Build (`v1.0.0` Candidate) | RC14 built from `9516fe0` and published as a GitHub Pre-release |
| **Phase F** | Firmware Security, Size, SquashFS, License & Compatibility Validation | In progress — RC14 image, package-provenance and release review recorded; upstream `cgi-io` licence clarification still open |
| **Phase G** | Controlled Physical Test Router Installation & Live LTE Verification | Pending — not performed on RC14; needs explicit authorization for router access |
| **Phase H** | Factory Reset, Soft Reboot & Cold Power-Cycle Persistence Testing | Pending — not performed on RC14 |
| **Phase I** | License Clearance Finalization & Official Public `v1.0.0` Release | Pending — RC14 is a Pre-release; stable `v1.0.0` not released |

## Current position (2026-12-18)

`v1.0.0-rc14` is published as a GitHub **Pre-release**. It is not promoted to stable. Moving to a stable `v1.0.0` requires hardware acceptance (Phases G–H), a resolved or explicitly accepted licence/source position, and a fresh build and release clearance for the exact commit that is released. The concrete checklist is in [docs/ENGINEERING_HANDOVER.md](docs/ENGINEERING_HANDOVER.md).
