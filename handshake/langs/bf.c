/* a plain Brainfuck interpreter: 30000 byte cells, EOF reads as 0 */
#include <stdio.h>
#include <stdlib.h>
int main(int c, char **v) {
        FILE *f = fopen(v[1], "rb"); if (!f) return 2;
        static char p[1 << 20]; size_t n = fread(p, 1, sizeof p, f); fclose(f);
        static unsigned char m[30000]; size_t d = 0;
        for (size_t i = 0; i < n; i++) switch (p[i]) {
        case '>': d++; break; case '<': d--; break;
        case '+': m[d]++; break; case '-': m[d]--; break;
        case '.': putchar(m[d]); break;
        case ',': { int ch = getchar(); m[d] = ch == EOF ? 0 : ch; } break;
        case '[': if (!m[d]) for (int k = 1; k; ) { i++; k += p[i] == '[' ? 1 : p[i] == ']' ? -1 : 0; } break;
        case ']': if (m[d]) for (int k = 1; k; ) { i--; k += p[i] == ']' ? 1 : p[i] == '[' ? -1 : 0; } break;
        }
        return 0;
}
