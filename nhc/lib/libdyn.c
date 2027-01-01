#include "libdyn.h"
#include <stdio.h>
#include <string.h>

static const int NOT_TABLE[3] = { K3_U, K3_T, K3_F };

int chunkic_version(void) { return 1; }

int chunkic_k3_not(unsigned k) { return k > 2 ? -1 : NOT_TABLE[k]; }

int chunkic_not(const uint8_t *in, uint8_t *out, size_t n) {
    if (n == 0) return 0;
    if (!in || !out) return -1;
    for (size_t i = 0; i < n; i++) out[i] = (uint8_t)~in[i];
    return 0;
}

/* same rule as libchunkic v1: na = 255-a, nb = 255-b, b-a = d, nb-na = nd, a-b = nb-na */
int chunkic_assert(uint8_t a, uint8_t b, uint8_t na, uint8_t nb, int d, int nd) {
    if (nb != 255 - b || na != 255 - a) return 0;
    int dn = (int)nb - (int)na, dp = (int)b - (int)a;
    if (dp != d || dn != nd) return 0;
    return (int)a - (int)b == dn;
}

int dyn_k3_and(int a, int b) {
    if (a < 0 || a > 2 || b < 0 || b > 2) return -1;
    if (a == K3_F || b == K3_F) return K3_F;
    if (a == K3_T) return b;
    if (b == K3_T) return a;
    return K3_U;
}

int dyn_k3_or(int a, int b) {
    if (a < 0 || a > 2 || b < 0 || b > 2) return -1;
    if (a == K3_T || b == K3_T) return K3_T;
    if (a == K3_F) return b;
    if (b == K3_F) return a;
    return K3_U;
}

int dyn_k3_from_char(char c) { return c == 'T' ? K3_T : c == 'F' ? K3_F : c == 'U' ? K3_U : -1; }
char dyn_k3_char(int k) { return k == K3_T ? 'T' : k == K3_F ? 'F' : k == K3_U ? 'U' : '?'; }

static int field(const char **p, char *dst, size_t cap) {
    const char *bar = strchr(*p, '|');
    if (!bar) return -1;
    size_t len = (size_t)(bar - *p);
    if (len == 0 || len >= cap) return -1;
    memcpy(dst, *p, len); dst[len] = 0;
    if (strpbrk(dst, "\r\n")) return -1;
    *p = bar + 1;
    return 0;
}

/* split6 from CHUNKIC.dyn: six '|' splits, the rest is the payload */
int dyn_parse(const char *line, dyn_chnk *c) {
    if (!line || !c || strncmp(line, "CHNK|", 5)) return -1;
    const char *p = line + 5;
    char st[8];
    if (field(&p, c->agent, sizeof c->agent) || field(&p, c->scope, sizeof c->scope) ||
        field(&p, c->op, sizeof c->op) || field(&p, c->target, sizeof c->target) ||
        field(&p, st, sizeof st)) return -1;
    if (st[1] || (c->state = dyn_k3_from_char(st[0])) < 0) return -1;
    size_t len = strcspn(p, "\r\n");
    if (p[len] && strspn(p + len, "\r\n") != strlen(p + len)) return -1; /* no embedded newline */
    if (len >= sizeof c->payload) return -1;
    memcpy(c->payload, p, len); c->payload[len] = 0;
    return 0;
}

int dyn_emit(const dyn_chnk *c, char *buf, size_t n) {
    if (!c || !buf) return -1;
    int w = snprintf(buf, n, "CHNK|%s|%s|%s|%s|%c|%s", c->agent, c->scope, c->op, c->target,
                     dyn_k3_char(c->state), c->payload);
    if (w < 0 || (size_t)w >= n) return -1;
    for (int i = 0; i < w; i++) if (buf[i] == '\r' || buf[i] == '\n') buf[i] = ' ';
    return w;
}

static const char *says(int k) {
    return k == K3_T ? "יודע שזה נכון" : k == K3_F ? "יודע שזה לא נכון" : "עדיין לא יודע";
}

int dyn_prose(const dyn_chnk *c, char *buf, size_t n) {
    if (!c || !buf) return -1;
    int w = snprintf(buf, n, "%s בודק את %s דרך %s (%s), ו%s%s%s.", c->agent, c->target, c->scope,
                     c->op, says(c->state), c->payload[0] ? ": " : "", c->payload);
    return (w < 0 || (size_t)w >= n) ? -1 : w;
}

static uint64_t be64(const uint8_t *p) { uint64_t v = 0; for (int i = 0; i < 8; i++) v = v << 8 | p[i]; return v; }

int dyn_chnk_header_read(const uint8_t *p, size_t n, dyn_chnk_header *h) {
    if (!p || !h || n < 32 || memcmp(p, "CHNK", 4)) return -1;
    h->state = p[4]; h->version = p[5]; h->ident = p[6]; h->flags = p[7];
    h->len_a = be64(p + 8); h->len_b = be64(p + 16); h->len_c = be64(p + 24);
    return 0;
}
