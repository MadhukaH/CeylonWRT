/*
 * SPDX-License-Identifier: ISC
 *
 * Copyright (C) 2026 CeylonWRT Contributors
 *
 * Permission to use, copy, modify, and/or distribute this software for any
 * purpose with or without fee is hereby granted, provided that the above
 * copyright notice and this permission notice appear in all copies.
 *
 * THE SOFTWARE IS PROVIDED "AS IS" AND THE AUTHOR DISCLAIMS ALL WARRANTIES
 * WITH REGARD TO THIS SOFTWARE INCLUDING ALL IMPLIED WARRANTIES OF
 * MERCHANTABILITY AND FITNESS. IN NO EVENT SHALL THE AUTHOR BE LIABLE FOR
 * ANY SPECIAL, DIRECT, INDIRECT, OR CONSEQUENTIAL DAMAGES OR ANY DAMAGES
 * WHATSOEVER RESULTING FROM LOSS OF USE, DATA OR PROFITS, WHETHER IN AN
 * ACTION OF CONTRACT, NEGLIGENCE OR OTHER TORTIOUS ACTION, ARISING OUT OF
 * OR IN CONNECTION WITH THE USE OR PERFORMANCE OF THIS SOFTWARE.
 *
 * Independently authored utility interface for ISC-licensed cgi-io main.c.
 * Derived strictly from the public call sites in ISC-licensed main.c.
 */

#ifndef CEYLONWRT_CGI_IO_UTIL_H
#define CEYLONWRT_CGI_IO_UTIL_H

#include <stddef.h>

char *datadup(const void *in, size_t len);
char *canonicalize_path(const char *path, size_t len);
char *postdecode(char **fields, int n_fields);
char **parse_command(const char *cmdline);

#endif /* CEYLONWRT_CGI_IO_UTIL_H */
