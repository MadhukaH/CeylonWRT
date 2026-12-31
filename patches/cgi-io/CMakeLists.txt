# SPDX-License-Identifier: ISC
# Copyright (C) 2026 CeylonWRT Contributors
# Independently authored CMakeLists.txt for cgi-io with CeylonWRT ISC util.c/util.h.

cmake_minimum_required(VERSION 3.10)
project(cgi-io C)

add_compile_options(-Os -Wall -Werror -Wmissing-declarations --std=gnu99)

find_library(UBOX_LIBRARY NAMES ubox REQUIRED)
find_library(UBUS_LIBRARY NAMES ubus REQUIRED)
find_path(UBOX_INCLUDE_DIR NAMES libubox/blobmsg.h REQUIRED)
find_path(UBUS_INCLUDE_DIR NAMES libubus.h REQUIRED)

add_executable(cgi-io main.c util.c multipart_parser.c)
target_include_directories(cgi-io PRIVATE ${UBOX_INCLUDE_DIR} ${UBUS_INCLUDE_DIR})
target_link_libraries(cgi-io ${UBOX_LIBRARY} ${UBUS_LIBRARY})

install(TARGETS cgi-io RUNTIME DESTINATION sbin)
