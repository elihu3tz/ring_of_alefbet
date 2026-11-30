/* Puddling only: group opaque text records; never execute them. */
#include <stdio.h>
#include <string.h>
#include <stdbool.h>
#include <stdlib.h>

#define MAX_RECORD 4096
typedef struct {
    size_t counts[256], total, bytes;
} puddles;

static void add_record(puddles *p, const unsigned char *line, size_t n) {
    if (n && line[n-1] == '\r') --n;
    if (!n) return;
    const unsigned key = n > 4 && memcmp(line, "git ", 4) == 0 ? line[4] : line[0];
    ++p->counts[key];
    ++p->total;
    p->bytes += n;
}

static int forward(FILE *in, puddles *p) {
    unsigned char line[MAX_RECORD];
    size_t n = 0;
    int c;
    while ((c = fgetc(in)) != EOF) {
        if (c == '\n') {
            add_record(p, line, n);
            n = 0;
        } else {
            if (n == sizeof line) { fprintf(stderr, "record too long\n"); return 2; }
            line[n++] = (unsigned char)c;
        }
    }
    if (ferror(in)) { perror("read"); return 2; }
    add_record(p, line, n);
    return 0;
}

/* Scan blocks from EOF to BOF, reconstruct each original record byte-for-byte. */
static int reverse(FILE *in, puddles *p) {
    unsigned char block[8192], line[MAX_RECORD];
    size_t n = 0;
    if (fseek(in, 0, SEEK_END) != 0) { perror("seek"); return 2; }
    long pos = ftell(in);
    if (pos < 0) { perror("tell"); return 2; }
    while (pos > 0) {
        size_t count = pos > (long)sizeof block ? sizeof block : (size_t)pos;
        pos -= (long)count;
        if (fseek(in, pos, SEEK_SET) != 0 || fread(block, 1, count, in) != count) {
            fprintf(stderr, "reverse read failed\n"); return 2;
        }
        for (size_t i = count; i > 0; --i) {
            unsigned char c = block[i-1];
            if (c == '\n') {
                add_record(p, line + sizeof line - n, n);
                n = 0;
            } else {
                if (n == sizeof line) { fprintf(stderr, "record too long\n"); return 2; }
                line[sizeof line - ++n] = c;
            }
        }
    }
    add_record(p, line + sizeof line - n, n);
    return 0;
}

int main(int argc, char **argv) {
    const bool backwards = argc == 3 && strcmp(argv[1], "--reverse") == 0;
    if (argc != 2 && !backwards) {
        fprintf(stderr, "usage: puddling [--reverse] INPUT\n"); return 2;
    }
    FILE *in = fopen(argv[backwards ? 2 : 1], "rb");
    if (!in) { perror("input"); return 2; }
    puddles p = {0};
    int rc = backwards ? reverse(in, &p) : forward(in, &p);
    fclose(in);
    if (rc) return rc;
    printf("{\"records\":%zu,\"payload_bytes\":%zu,\"puddles\":[", p.total, p.bytes);
    int comma = 0;
    for (unsigned i=0; i<256; i++) if (p.counts[i]) {
        printf("%s{\"key_u8\":%u,\"count\":%zu}", comma ? "," : "", i, p.counts[i]);
        comma = 1;
    }
    puts("]}");
    return 0;
}
