// f.cpp: YML and YMLC on C++. F comes in on stdin, from F.yml (base 64) or F.ymlc (base 85), so no copy of either is written.
// Owner, 2026-12-30T18:36:07Z: "פייתון על  #F וYML על C++". F and @els are those of els-model/els.cpp: e^s = log(s) + F, two doubles per part.
//   f fwd|rev C.marshal E.marshal < F.yml|F.ymlc    every C=k/1440, 1 to 1440 or 1440 to 1, bit for bit with E.marshal; exit 0 or 125
//   f bytes < F.yml|F.ymlc                          the bytes of F
//   f b85   < F.yml                                 F in base 85, 100 digits a line, as in F.ymlc
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <fstream>
#include <iostream>
#include <iterator>
#include <string>
typedef std::string S;
static const int N = 1440;
static const S A64 = "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+/", A85 = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz!#$%&()*+-;<=>?@^_`{|}~";
static S all(std::istream &f) { return S(std::istreambuf_iterator<char>(f), {}); }
static double d(const S &b, size_t i) { uint64_t v = 0; for (int k = 8; k-- > 0;) v = v << 8 | uint8_t(b[i + k]); double x; memcpy(&x, &v, 8); return x; }
static double back(double L, double hi, double lo) { double t = L + hi, u = t - L, e = (L - (t - u)) + (hi - u); return t + (e + lo); }
static bool same(double a, double b) { return !memcmp(&a, &b, 8); }

static bool read_F(const S &s, S &out) {
    bool y = s.find("\n.WRITING: YMLC\n") != S::npos || s.rfind(".WRITING: YMLC\n", 0) == 0; S key = y ? "\nF: |\n" : "\nF: !!binary |\n", g;
    size_t i = s.find(key); if (i == S::npos || s.find("\nROOT: \"$elihu3tz\"\n") == S::npos || s.find("\nENV: \"$els\"\n") == S::npos) return false;
    for (i += key.size(); s.compare(i, 2, "  ") == 0; i++) for (i += 2; i < s.size() && s[i] != '\n'; i++) g += s[i];
    const S &A = y ? A85 : A64; size_t n = y ? 5 : 4, m = n - 1, pad = 0;
    if (!y) while (!g.empty() && g.back() == '=') { g.pop_back(); }
    while (g.size() % n) { g += y ? '~' : 'A'; pad++; }
    if (pad > n - 2) return false;
    for (size_t j = 0; j < g.size(); j += n) { uint64_t v = 0; for (size_t k = 0; k < n; k++) { size_t q = A.find(g[j + k]); if (q == S::npos) return false; v = v * A.size() + q; } if (v >> (8 * m)) return false; for (size_t k = m; k-- > 0;) out += char(v >> (8 * k)); }
    out.resize(out.size() - pad); return true;
}

int main(int c, char **v) {
    S m = c > 1 ? v[1] : "", F; if (!read_F(all(std::cin), F)) { puts("CHNK|C++|F is not read|exit=125"); return 125; }
    if (m == "bytes") { fwrite(F.data(), 1, F.size(), stdout); return 0; }
    if (m == "b85") {
        size_t pad = (4 - F.size() % 4) % 4; F.append(pad, '\0'); S o;
        for (size_t i = 0; i < F.size(); i += 4) { uint32_t w = 0; for (int k = 0; k < 4; k++) w = w << 8 | uint8_t(F[i + k]); char q[5]; for (int k = 5; k-- > 0; w /= 85) q[k] = A85[w % 85]; o.append(q, 5); }
        o.resize(o.size() - pad); for (size_t i = 0; i < o.size(); i += 100) printf("  %s\n", o.substr(i, 100).c_str()); return 0;
    }
    if (c < 4) return 2;
    std::ifstream fc(v[2], std::ios::binary), fe(v[3], std::ios::binary); S C = all(fc), E = all(fe); int n = 0, a = 0, z = 0;
    if (C.size() != 5 + 32u * N || E.size() != 5 + 17u * N || F.size() != 5 + 39u * N) { puts("CHNK|C++|the sizes are not the expected marshal|exit=125"); return 125; }
    for (int j = 0; j < N; j++) {
        int k = m == "rev" ? N - 1 - j : j; size_t l = 5 + 32u * k + 16, f = 5 + 39u * k + 6, e = 5 + 17u * k + 1; if (!j) a = k + 1; z = k + 1;
        n += same(back(d(C, l), d(F, f), d(F, f + 17)), d(E, e)) && same(back(d(C, l + 8), d(F, f + 8), d(F, f + 25)), d(E, e + 8));
    }
    printf("C=%d to %d|e^s %d/%d", a, z, n, N); return n == N ? 0 : 125;
}
