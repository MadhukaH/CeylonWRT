# TechDisk WRT Branding

The Home LTE Edition uses an original SVG mark, a matching favicon and a teal
Argon palette. The SVG assets are under `files/www/luci-static/` and are served
locally by LuCI. The mark is also used on the login page.

During image preparation, `scripts/apply-patches.sh` extracts the SHA-256-pinned
Argon stylesheet and head template, preserves their upstream notices, and adds
the local stylesheet and favicon. The script stops if the expected title
template changes. The theme's online wallpaper is disabled in factory defaults.

The About TechDisk WRT page is under **System** in LuCI. It reads the installed
TechDisk release marker and live system board information. The SSH login banner
uses `/etc/banner` and an interactive profile script for live OpenWrt, kernel and
hardware information.

The repository link on the About page opens only when selected. Branding has
no remote fonts, analytics, advertisements or activation requests. Visual
behavior and theme integration still require a candidate build and browser
verification.
