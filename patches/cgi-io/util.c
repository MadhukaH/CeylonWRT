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
 * Independently authored replacement helpers for cgi-io, specified strictly
 * from the call sites and security comments in ISC-licensed main.c and
 * standard CGI/RFC 3986/POSIX interfaces.
 */

#include "util.h"

#include <ctype.h>
#include <errno.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>
#include <strings.h>
#include <unistd.h>

#define CGI_POST_MAX_BYTES 65536U

char *
datadup(const void *in, size_t len)
{
	char *copy;

	if (!in || len == SIZE_MAX)
		return NULL;

	copy = malloc(len + 1);
	if (!copy)
		return NULL;

	if (len > 0)
		memcpy(copy, in, len);
	copy[len] = '\0';
	return copy;
}

struct path_seg {
	const char *ptr;
	size_t len;
};

char *
canonicalize_path(const char *path, size_t len)
{
	bool is_abs;
	size_t max_segs;
	struct path_seg *stack;
	size_t depth = 0;
	size_t pos = 0;
	size_t total_len;
	size_t i;
	char *out;
	char *dst;

	if (!path || len == 0)
		return NULL;

	/* Reject embedded NUL bytes to prevent ACL/syscall truncation mismatch. */
	if (memchr(path, '\0', len) != NULL)
		return NULL;

	is_abs = (path[0] == '/');
	max_segs = (len / 2) + 2;
	stack = calloc(max_segs, sizeof(*stack));
	if (!stack)
		return NULL;

	while (pos < len) {
		size_t start;
		size_t slen;

		while (pos < len && path[pos] == '/')
			pos++;
		if (pos >= len)
			break;

		start = pos;
		while (pos < len && path[pos] != '/')
			pos++;
		slen = pos - start;

		if (slen == 1 && path[start] == '.')
			continue;

		if (slen == 2 && path[start] == '.' && path[start + 1] == '.') {
			if (depth > 0) {
				depth--;
			} else if (!is_abs) {
				/* Fail closed on relative upward traversal. */
				free(stack);
				return NULL;
			}
			continue;
		}

		stack[depth].ptr = path + start;
		stack[depth].len = slen;
		depth++;
	}

	if (depth == 0) {
		free(stack);
		if (!is_abs)
			return NULL;
		return datadup("/", 1);
	}

	total_len = is_abs ? 1 : 0;
	for (i = 0; i < depth; i++)
		total_len += stack[i].len + (i > 0 ? 1 : 0);

	out = malloc(total_len + 1);
	if (!out) {
		free(stack);
		return NULL;
	}

	dst = out;
	if (is_abs)
		*dst++ = '/';

	for (i = 0; i < depth; i++) {
		if (i > 0)
			*dst++ = '/';
		memcpy(dst, stack[i].ptr, stack[i].len);
		dst += stack[i].len;
	}
	*dst = '\0';

	free(stack);
	return out;
}

static int
hex_nibble(unsigned char c)
{
	if (c >= '0' && c <= '9')
		return c - '0';
	if (c >= 'a' && c <= 'f')
		return 10 + (c - 'a');
	if (c >= 'A' && c <= 'F')
		return 10 + (c - 'A');
	return -1;
}

static bool
url_decode_inplace(char *str)
{
	const unsigned char *src = (const unsigned char *)str;
	unsigned char *dst = (unsigned char *)str;

	while (*src) {
		if (*src == '+') {
			*dst++ = ' ';
			src++;
		} else if (*src == '%') {
			int hi = hex_nibble(src[1]);
			int lo = (hi >= 0) ? hex_nibble(src[2]) : -1;
			unsigned char byte;

			if (hi < 0 || lo < 0)
				return false;
			byte = (unsigned char)((hi << 4) | lo);
			if (byte == '\0')
				return false;
			*dst++ = byte;
			src += 3;
		} else {
			*dst++ = *src++;
		}
	}
	*dst = '\0';
	return true;
}

static bool
read_exact_stdin(char *buf, size_t expected)
{
	size_t got = 0;

	while (got < expected) {
		ssize_t r = read(STDIN_FILENO, buf + got, expected - got);

		if (r < 0) {
			if (errno == EINTR)
				continue;
			return false;
		}
		if (r == 0)
			return false;
		got += (size_t)r;
	}
	return true;
}

char *
postdecode(char **fields, int n_fields)
{
	const char *ct;
	const char *cl_env;
	char *buf = NULL;
	size_t body_len = 0;
	char *cursor;
	int i;

	if (!fields || n_fields <= 0)
		return NULL;

	for (i = 0; i < n_fields; i++)
		fields[2 * i + 1] = NULL;

	ct = getenv("CONTENT_TYPE");
	if (ct && strncasecmp(ct, "application/x-www-form-urlencoded", 33) != 0)
		return NULL;

	cl_env = getenv("CONTENT_LENGTH");
	if (cl_env) {
		char *endp = NULL;
		unsigned long parsed;

		if (*cl_env == '\0' || *cl_env == '-' || *cl_env == '+')
			return NULL;
		errno = 0;
		parsed = strtoul(cl_env, &endp, 10);
		if (errno != 0 || !endp || *endp != '\0' || parsed == 0 || parsed > CGI_POST_MAX_BYTES)
			return NULL;

		body_len = (size_t)parsed;
		buf = malloc(body_len + 1);
		if (!buf)
			return NULL;
		if (!read_exact_stdin(buf, body_len)) {
			free(buf);
			return NULL;
		}
		buf[body_len] = '\0';
	} else {
		buf = malloc(CGI_POST_MAX_BYTES + 1);
		if (!buf)
			return NULL;
		while (body_len < CGI_POST_MAX_BYTES) {
			ssize_t r = read(STDIN_FILENO, buf + body_len, CGI_POST_MAX_BYTES - body_len);

			if (r < 0) {
				if (errno == EINTR)
					continue;
				free(buf);
				return NULL;
			}
			if (r == 0)
				break;
			body_len += (size_t)r;
		}
		if (body_len == 0) {
			free(buf);
			return NULL;
		}
		/* Reject oversized bodies when CONTENT_LENGTH was omitted. */
		if (body_len == CGI_POST_MAX_BYTES) {
			char extra;
			ssize_t r = read(STDIN_FILENO, &extra, 1);
			if (r > 0) {
				free(buf);
				return NULL;
			}
		}
		buf[body_len] = '\0';
	}

	if (memchr(buf, '\0', body_len) != NULL) {
		free(buf);
		return NULL;
	}

	cursor = buf;
	while (cursor && *cursor) {
		char *amp = strchr(cursor, '&');
		char *eq;

		if (amp)
			*amp = '\0';

		eq = strchr(cursor, '=');
		if (eq) {
			char *key = cursor;
			char *val = eq + 1;

			*eq = '\0';
			if (!url_decode_inplace(key) || !url_decode_inplace(val)) {
				free(buf);
				return NULL;
			}

			for (i = 0; i < n_fields; i++) {
				if (fields[2 * i] && strcmp(fields[2 * i], key) == 0) {
					fields[2 * i + 1] = (*val != '\0') ? val : NULL;
					break;
				}
			}
		}

		cursor = amp ? (amp + 1) : NULL;
	}

	return buf;
}

static bool
is_cmd_space(unsigned char c)
{
	return c == ' ' || c == '\t' || c == '\n' || c == '\r';
}

/*
 * Two-pass token splitter matching the exact contiguous layout required by
 * ISC-licensed main.c:
 * - Single heap allocation freed with free(args).
 * - Before main.c splits tokens in-place via `args[i][-1] = 0`, all tokens are
 *   stored contiguously separated by a single ASCII space (' '), so
 *   `args[1] - args[0] - 1` yields the leading token length and `args[0]`
 *   holds the full normalized command line for ACL validation.
 */
static bool
scan_command_tokens(const char *cmdline, char **vec_out, char *str_out,
                    size_t *argc_out, size_t *chars_out)
{
	const char *p = cmdline;
	size_t argc = 0;
	size_t chars = 0;

	while (*p) {
		bool in_single = false;
		bool in_double = false;
		size_t tok_start;

		while (*p && is_cmd_space((unsigned char)*p))
			p++;
		if (!*p)
			break;

		if (argc > 0) {
			if (str_out)
				str_out[chars] = ' ';
			chars++;
		}
		tok_start = chars;
		if (vec_out)
			vec_out[argc] = str_out + tok_start;

		while (*p) {
			char c = *p;

			if (!in_single && !in_double && is_cmd_space((unsigned char)c))
				break;

			if (!in_double && c == '\'') {
				in_single = !in_single;
				p++;
				continue;
			}

			if (!in_single && c == '"') {
				in_double = !in_double;
				p++;
				continue;
			}

			if (!in_single && c == '\\') {
				p++;
				if (!*p)
					return false;
				if (str_out)
					str_out[chars] = *p;
				chars++;
				p++;
				continue;
			}

			if (str_out)
				str_out[chars] = c;
			chars++;
			p++;
		}

		if (in_single || in_double)
			return false;

		argc++;
	}

	if (str_out)
		str_out[chars] = '\0';
	if (vec_out)
		vec_out[argc] = NULL;

	if (argc_out)
		*argc_out = argc;
	if (chars_out)
		*chars_out = chars;

	return argc > 0;
}

char **
parse_command(const char *cmdline)
{
	size_t argc = 0;
	size_t chars = 0;
	size_t vec_bytes;
	char **vec;
	char *str_buf;

	if (!cmdline)
		return NULL;

	if (!scan_command_tokens(cmdline, NULL, NULL, &argc, &chars))
		return NULL;

	if (argc > (SIZE_MAX / sizeof(char *)) - 2)
		return NULL;
	vec_bytes = (argc + 1) * sizeof(char *);
	if (chars >= SIZE_MAX - vec_bytes)
		return NULL;

	vec = malloc(vec_bytes + chars + 1);
	if (!vec)
		return NULL;

	str_buf = (char *)(vec + argc + 1);
	if (!scan_command_tokens(cmdline, vec, str_buf, NULL, NULL)) {
		free(vec);
		return NULL;
	}

	return vec;
}
