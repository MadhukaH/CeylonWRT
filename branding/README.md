# CeylonWRT branding

The Home LTE Edition uses the supplied lion wordmark and icon in the LuCI
interface. The login page uses a locally served background image. The design uses
visible field labels and a responsive panel while retaining the Argon
authentication form. Template customization is applied by customize-login.py
during image preparation. Assets live
under files/www/luci-static/techdisk/. The existing internal directory and
package names are retained for compatibility.

During image preparation, scripts/apply-patches.sh extracts the pinned Argon
stylesheet and templates, preserves upstream notices, and applies the local
branding. Template changes are checked before replacement. The login page
does not load an online wallpaper.

The About CeylonWRT page under System displays the installed release marker,
live board information and developer links. The ASCII login banner is supplied by
/etc/banner, with live system information from the interactive profile script.
BusyBox and OpenWrt retain their upstream identification.

Visual behavior and theme integration require verification in a candidate build.
