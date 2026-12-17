/* libdyn — native library for CHUNKIC-DYN/1 (.dyn) and .chnk
 * ABI superset of libchunkic.so v1: same four symbols, same K3 encoding.
 * K3: U=0, F=1, T=2. Any other value is invalid (-1).
 * AUDIT_ONLY: nothing here executes, loads, or writes outside the caller's buffers. */
#ifndef LIBDYN_H
#define LIBDYN_H
#include <stddef.h>
#include <stdint.h>

enum { K3_U = 0, K3_F = 1, K3_T = 2 };

/* libchunkic v1 compatible */
int chunkic_version(void);                                   /* 1 */
int chunkic_k3_not(unsigned k);                              /* T<->F, U=U, else -1 */
int chunkic_not(const uint8_t *in, uint8_t *out, size_t n);  /* out[i] = ~in[i]; NULL with n>0 -> -1 */
int chunkic_assert(uint8_t a, uint8_t b, uint8_t na, uint8_t nb, int d, int nd);

/* strong Kleene */
int dyn_k3_and(int a, int b);
int dyn_k3_or(int a, int b);
int dyn_k3_from_char(char c);                                 /* 'T','F','U' -> 2,1,0, else -1 */
char dyn_k3_char(int k);                                      /* 2,1,0 -> 'T','F','U', else '?' */

/* one CHNK record: CHNK|agent|scope|operation|target|state|payload (payload may hold '|') */
typedef struct {
    char agent[64], scope[64], op[64], target[256];
    int  state;                 /* K3 */
    char payload[1024];
} dyn_chnk;

int dyn_parse(const char *line, dyn_chnk *out);               /* 0 ok, -1 not a CHNK record */
int dyn_emit(const dyn_chnk *c, char *buf, size_t n);         /* bytes written, -1 if it does not fit */
int dyn_prose(const dyn_chnk *c, char *buf, size_t n);        /* Hebrew projection, not an authority grant */

/* .chnk binary header (first 32 bytes, big-endian lengths) */
typedef struct {
    uint8_t  state, version, ident, flags;  /* bytes 4..7 */
    uint64_t len_a, len_b, len_c;           /* bytes 8..31 as read; meaning U until defined */
} dyn_chnk_header;

int dyn_chnk_header_read(const uint8_t *p, size_t n, dyn_chnk_header *h); /* 0 ok, -1 not .chnk */
#endif
