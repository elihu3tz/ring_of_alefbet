/* Puddling only: group opaque text records; never execute them. */
#include <stdio.h>
#include <string.h>
#include <stdlib.h>

int main(int argc, char **argv) {
    if (argc != 2) { fprintf(stderr, "usage: puddling INPUT\n"); return 2; }
    FILE *in = fopen(argv[1], "rb");
    if (!in) { perror("input"); return 2; }
    unsigned char line[4096];
    size_t counts[256] = {0}, total = 0, bytes = 0, n = 0;
    int c;
    while ((c = fgetc(in)) != EOF) {
        if (c != '\n') {
            if (n == sizeof line) { fprintf(stderr,"record too long\n"); fclose(in); return 2; }
            line[n++] = (unsigned char)c;
            continue;
        }
        if (n && line[n-1] == '\r') --n;
        if (n) { ++counts[n > 4 && memcmp(line, "git ", 4) == 0 ? line[4] : line[0]]; ++total; bytes += n; }
        n = 0;
    }
    if (ferror(in)) { perror("read"); fclose(in); return 2; }
    if (n && line[n-1] == '\r') --n;
    if (n) { ++counts[n > 4 && memcmp(line, "git ", 4) == 0 ? line[4] : line[0]]; ++total; bytes += n; }
    fclose(in);
    printf("{\"records\":%zu,\"payload_bytes\":%zu,\"puddles\":[", total, bytes);
    int comma=0;
    for (unsigned i=0;i<256;i++) if (counts[i]) {
        printf("%s{\"key_u8\":%u,\"count\":%zu}",comma?",":"",i,counts[i]);
        comma=1;
    }
    puts("]}");
    return 0;
}
