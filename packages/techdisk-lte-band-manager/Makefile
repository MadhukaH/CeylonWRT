# SPDX-License-Identifier: GPL-2.0-only
# Copyright (C) 2026 TechDisk (https://github.com/MadhukaH/TechDisk-WRT)

include $(TOPDIR)/rules.mk

PKG_NAME:=techdisk-lte-band-manager
PKG_VERSION:=1.0.0
PKG_RELEASE:=1
PKG_LICENSE:=GPL-2.0-only
PKG_MAINTAINER:=TechDisk <https://github.com/MadhukaH/TechDisk-WRT>

include $(INCLUDE_DIR)/package.mk

define Package/techdisk-lte-band-manager
  SECTION:=net
  CATEGORY:=Network
  TITLE:=TechDisk WRT Independent LTE Band Manager
  URL:=https://github.com/MadhukaH/TechDisk-WRT
  PKGARCH:=all
  DEPENDS:=+sms-tool +flock +coreutils-timeout
  PROVIDES:=modemband
endef

define Package/techdisk-lte-band-manager/description
  Independent GPL-2.0-only LTE band management engine for TechDisk WRT.
  Provides the /usr/bin/modemband.sh CLI and JSON interface for LuCI
  band selection with safe bitwise mask validation and LT72-A support.
endef

define Package/techdisk-lte-band-manager/conffiles
/etc/config/modemband
endef

define Build/Compile
endef

define Package/techdisk-lte-band-manager/install
	$(INSTALL_DIR) $(1)/usr/bin
	$(INSTALL_BIN) ./files/usr/bin/modemband.sh $(1)/usr/bin/modemband.sh
	$(INSTALL_DIR) $(1)/etc/config
	$(INSTALL_CONF) ./files/etc/config/modemband $(1)/etc/config/modemband
endef

$(eval $(call BuildPackage,techdisk-lte-band-manager))
