// els.cpp: $els in C++, C is marshal. Owner, 2026-12-29 03:09Z:
//   "אם תמדל ב$els שe^s=log(s) כשs=i*pi*C אז ה@els שזה הייצוג שלו בקריאה (אפשר גם F ו#F בקוד) יספוג את השגיאה לחלוטין"
//   "אתה יכול למדל את הels אצלך בC++ כשC זה מרשל וההפרש ממנו יכול להיות py וביחד איתו pyc"
// Our reading (co-authored): C.marshal holds C=k/1440 and log(s); F = e^s-log(s), the difference from it, is F.py and F.pyc; @els reads both and gives e^s back.
//   F  = the difference when written, #F = the same F by its name when read (# is C's own "as text").
//   The difference as in the namespace, kitmember members/marshal-c/marshal_kit.c: NOT(cpp) = cc - cpp.
// F is two doubles per part (hi+lo), and that is the whole difference of the two doubles, with no rounding left over.
// marshal version 2: ints 'i', complex 'y', tuples '(' with a 4-byte count, everything little endian; the bytes are those of Python's marshal.dumps(x, 2).
// The boundary beside it, 03:13Z: "yml וymlc (שכבת הגבול) ממלאים אותו תפקיד כמו py וpyc", and 03:15Z: "לשמור על בסיס 64 כשהels בבסיס 85":
//   F.yml holds the same F in base 64, F.ymlc in base 85; here F.ymlc is read as bytes and compared with F.pyc.
//   els write <dir>          C.marshal, E.marshal (e^s, for checking only), F.py
//   els read <dir>           C.marshal + F.pyc -> e^s, compared bit for bit
//   els counter <dir>        every single bit of C.marshal and of F, turned one at a time
// Exit: 0 all as expected, 125 otherwise.
#include <cmath>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <fstream>
#include <iterator>
#include <string>
#include <vector>
typedef uint8_t u8;                                   // as in differential_marshal.h
typedef std::vector<u8> Bytes;
struct Z { double re, im; };
struct Two { Z hi, lo; };
struct Rec { int32_t k, n; Z L; };
static const int32_t N = 1440;
static const double PI = 3.14159265358979323846;

static uint64_t bits(double x) { uint64_t u; memcpy(&u, &x, 8); return u; }
static bool same(double a, double b) { return bits(a) == bits(b); }
static bool same(Z a, Z b) { return same(a.re, b.re) && same(a.im, b.im); }

// s = i*pi*C, C = k/n
static double x_of(int32_t k, int32_t n) { return PI * k / n; }
static Z exp_s(int32_t k, int32_t n) { double x = x_of(k, n); return {std::cos(x), std::sin(x)}; }   // e^(i*pi*C)
static Z log_s(int32_t k, int32_t n) { double x = x_of(k, n); return {std::log(x), PI / 2}; }        // log(pi*C) + i*pi/2

// a - b = hi + lo exactly
static void diff(double a, double b, double &hi, double &lo) { hi = a - b; double t = hi - a; lo = (a - (hi - t)) - (b + t); }
static double back(double L, double hi, double lo) { double t = L + hi, u = t - L, e = (L - (t - u)) + (hi - u); return t + (e + lo); }
static Two F_of(Z E, Z L) { Two f; diff(E.re, L.re, f.hi.re, f.lo.re); diff(E.im, L.im, f.hi.im, f.lo.im); return f; }
static Z els(Z L, Two F) { return {back(L.re, F.hi.re, F.lo.re), back(L.im, F.hi.im, F.lo.im)}; }     // @els

// ---- marshal, writing
static void w32(Bytes &o, uint32_t v) { for (int i = 0; i < 4; i++) o.push_back(u8(v >> (8 * i))); }
static void wd(Bytes &o, double d) { uint64_t v = bits(d); for (int i = 0; i < 8; i++) o.push_back(u8(v >> (8 * i))); }
static void wt(Bytes &o, uint32_t n) { o.push_back('('); w32(o, n); }
static void wi(Bytes &o, int32_t v) { o.push_back('i'); w32(o, uint32_t(v)); }
static void wz(Bytes &o, Z z) { o.push_back('y'); wd(o, z.re); wd(o, z.im); }

// ---- marshal, reading; ok turns false at the first byte that is not as expected
struct Reader {
    const u8 *p; size_t n, i = 0; bool ok = true;
    Reader(const u8 *p, size_t n) : p(p), n(n) {}
    u8 r8() { if (i >= n) { ok = false; return 0; } return p[i++]; }
    uint32_t r32() { uint32_t v = 0; for (int k = 0; k < 4; k++) v |= uint32_t(r8()) << (8 * k); return v; }
    double rd() { uint64_t v = 0; for (int k = 0; k < 8; k++) v |= uint64_t(r8()) << (8 * k); double d; memcpy(&d, &v, 8); return d; }
    void want(u8 t) { if (r8() != t) ok = false; }
    void tuple(uint32_t c) { want('('); if (r32() != c) ok = false; }
    int32_t in() { want('i'); return int32_t(r32()); }
    Z z() { want('y'); Z v; v.re = rd(); v.im = rd(); return v; }
    void skip(size_t k) { if (k > n - i) { ok = false; i = n; } else i += k; }
    // one object of a .pyc of Python 3.13; the high bit of the type is Python's own "may be referred to"
    void any(int depth = 0) {
        u8 t = r8() & 0x7f;
        if (!ok || depth > 20) { ok = false; return; }
        switch (t) {
            case 'N': case 'T': case 'F': case '.': case 'S': case '0': return;
            case 'i': case 'r': skip(4); return;
            case 'g': skip(8); return;
            case 'y': skip(16); return;
            case 's': case 't': case 'u': case 'a': case 'A': skip(r32()); return;
            case 'z': case 'Z': skip(r8()); return;
            case ')': for (int c = r8(); c > 0 && ok; c--) any(depth + 1); return;
            case '(': for (uint32_t c = r32(); c > 0 && ok; c--) any(depth + 1); return;
            default: ok = false;
        }
    }
};

static bool read_C(const Bytes &b, std::vector<Rec> &out) {
    Reader r(b.data(), b.size()); out.clear(); r.tuple(N);
    for (int k = 1; k <= N && r.ok; k++) { Rec c; r.tuple(3); c.k = r.in(); c.n = r.in(); c.L = r.z(); if (c.k != k || c.n != N) r.ok = false; out.push_back(c); }
    return r.ok && r.i == r.n;
}
static bool read_F(const u8 *p, size_t n, std::vector<Two> &out) {
    Reader r(p, n); out.clear(); r.tuple(N);
    for (int k = 0; k < N && r.ok; k++) { Two f; r.tuple(2); f.hi = r.z(); f.lo = r.z(); out.push_back(f); }
    return r.ok && r.i == r.n;
}
// the F bytes inside F.pyc: header of 16, then the code object; F is the one bytes constant
static bool pyc_F(const Bytes &b, size_t &at, size_t &len) {
    if (b.size() < 16 || b[0] != 0xf3 || b[1] != 0x0d || b[2] != 0x0d || b[3] != 0x0a) return false;                       // Python 3.13
    if (b[4] != 3 || b[5] || b[6] || b[7]) return false;                                                                    // tied to F.py by the hash of its bytes, as in ma_marshal_verify.py
    Reader r(b.data(), b.size()); r.i = 16; if ((r.r8() & 0x7f) != 'c') return false;
    r.skip(20); r.any(); u8 t = r.r8() & 0x7f; uint32_t c = t == ')' ? r.r8() : t == '(' ? r.r32() : 0; bool found = false;  // 5 numbers, the code, the constants
    for (; c > 0 && r.ok; c--) if (r.i < r.n && (r.p[r.i] & 0x7f) == 's' && !found) { r.r8(); len = r.r32(); at = r.i; r.skip(len); found = true; } else r.any();
    for (int k = 0; k < 6; k++) r.any();
    r.skip(4); r.any(); r.any();
    return r.ok && found && r.i == r.n;
}

// the F bytes inside F.ymlc: the lines under "F: |", 4 bytes in 5 digits, as Python's b85, in the alphabet of ring-map base85.asm (whose own words are 3 digits of a tagged word)
static bool ymlc_F(const Bytes &b, Bytes &out) {
    static const char A[] = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz!#$%&()*+-;<=>?@^_`{|}~";
    std::string s(b.begin(), b.end()); size_t i = s.find("\nF: |\n"); if (i == std::string::npos) return false;
    uint64_t v = 0; int n = 0; out.clear(); i += 6;
    auto put = [&](int bytes) { if (v >> 32) return false; for (int k = 0; k < bytes; k++) out.push_back(u8(v >> (24 - 8 * k))); v = 0; n = 0; return true; };   // 85^5 > 2^32: a code past 2^32 has no value
    for (; i + 2 < s.size() && s[i] == ' ' && s[i + 1] == ' '; i++)
        for (i += 2; i < s.size() && s[i] != '\n'; i++) { const char *q = s[i] ? strchr(A, s[i]) : nullptr; if (!q) return false; v = v * 85 + uint64_t(q - A); if (++n == 5 && !put(4)) return false; }
    if (n == 1) return false;
    if (n) { int left = n - 1; for (; n < 5; n++) v = v * 85 + 84; if (!put(left)) return false; }
    return true;
}

static std::vector<Z> EE, LL;                         // e^s and log(s) of this machine, k=1..1440
struct Count { int back = 0, whole = 0, one = 0; };
static Count check(const std::vector<Rec> &C, const std::vector<Two> &F) {
    Count c;
    for (int k = 0; k < N; k++) {
        Z E = EE[k], e = els(C[k].L, F[k]); Two f = F_of(e, C[k].L);
        c.back += same(e, E); c.whole += same(f.hi, F[k].hi) && same(f.lo, F[k].lo) && same(C[k].L, LL[k]);
        c.one += same(C[k].L.re + F[k].hi.re, E.re) && same(C[k].L.im + F[k].hi.im, E.im);
    }
    return c;
}
// the same as check() with both counts N, stopping at the first record that differs
static bool holds(const std::vector<Rec> &C, const std::vector<Two> &F, int from) {
    for (int j = 0; j < N; j++) { int k = (from + j) % N; Z e = els(C[k].L, F[k]); Two f = F_of(e, C[k].L); if (!same(e, EE[k]) || !same(C[k].L, LL[k]) || !same(f.hi, F[k].hi) || !same(f.lo, F[k].lo)) return false; }
    return true;
}
static bool load(const std::string &p, Bytes &b) { std::ifstream f(p, std::ios::binary); if (!f) return false; b.assign(std::istreambuf_iterator<char>(f), {}); return true; }
static void save(const std::string &p, const void *d, size_t n) { std::ofstream(p, std::ios::binary).write((const char *)d, std::streamsize(n)); }
#ifndef HOST
#define HOST "C++"
#endif
#define HIS "root=$elihu3tz|env=$els|ran=container"
static int rc = 0;
#define ROW(F, got, want) do { bool q = (got) == (want); if (!q) rc = 125; printf("CHNK|els|" HOST "|%s|%ld%s%ld|%s\n", F, long(got), q ? "==" : "!=", long(want), q ? HIS : "exit=125|ran=container"); } while (0)
#define READ(F) #F                                    // #F: F by its name

int main(int argc, char **argv) {
    if (argc < 3) { fprintf(stderr, "els write|read|counter <dir>\n"); return 2; }
    for (int k = 1; k <= N; k++) { EE.push_back(exp_s(k, N)); LL.push_back(log_s(k, N)); }
    std::string cmd = argv[1], d = std::string(argv[2]) + "/";
    if (cmd == "write") {
        Bytes c, e, f; wt(c, N); wt(e, N); wt(f, N); std::vector<size_t> cut;
        for (int k = 1; k <= N; k++) {
            Z E = exp_s(k, N), L = log_s(k, N); Two F = F_of(E, L);
            wt(c, 3); wi(c, k); wi(c, N); wz(c, L); wz(e, E); cut.push_back(f.size()); wt(f, 2); wz(f, F.hi); wz(f, F.lo);
        }
        cut.push_back(f.size()); save(d + "C.marshal", c.data(), c.size()); save(d + "E.marshal", e.data(), e.size());
        std::string s = "# F.py: F = e^s-log(s), s=i*pi*C, C=k/1440. Written by els.cpp; the difference from C.marshal.\n# Bytes of marshal version 2: 1440 times (hi, lo), hi+lo = the whole difference.\nF = (\n    b\"";
        char h[8]; for (int i = 0; i < 5; i++) { snprintf(h, 8, "\\x%02x", f[i]); s += h; } s += "\"\n";
        for (int k = 1; k <= N; k++) { s += "    b\""; for (size_t i = cut[k - 1]; i < cut[k]; i++) { snprintf(h, 8, "\\x%02x", f[i]); s += h; } s += "\"  # C=" + std::to_string(k) + "/1440\n"; }
        s += ")\n"; save(d + "F.py", s.data(), s.size());
        printf("CHNK|els|" HOST "|write|C.marshal=%zuB|E.marshal=%zuB|F in F.py=%zuB|ran=container\n", c.size(), e.size(), f.size()); return 0;
    }
    Bytes cb, pb, yb, yf; std::vector<Rec> C; std::vector<Two> F; size_t at = 0, len = 0;
    if (!load(d + "C.marshal", cb) || !load(d + "F.pyc", pb) || !load(d + "F.ymlc", yb) || !read_C(cb, C) || !pyc_F(pb, at, len) || !read_F(&pb[at], len, F) || !ymlc_F(yb, yf)) { printf("CHNK|els|" HOST "|read|the bytes are not the expected marshal|exit=125|ran=container\n"); return 125; }
    if (cmd == "read") {
        Count c = check(C, F);
        ROW("@els: log(s)+" READ(F) " gives e^s bit for bit", c.back, N); ROW("e^s-log(s) gives " READ(F) " bit for bit", c.whole, N);
        ROW("bytes of " READ(F) " in F.ymlc (base 85) as in F.pyc", yf.size() == len && !memcmp(yf.data(), &pb[at], len) ? len : 0, len);
        printf("CHNK|els|" HOST "|F in one double instead of two|%d of %d|co-authored|ran=container\n", c.one, N);
    } else {
        long turned = 0, seen = 0; std::vector<Rec> C2; std::vector<Two> F2; Bytes fb(pb.begin() + long(at), pb.begin() + long(at + len));
        for (size_t i = 0; i < cb.size() * 8; i++) { cb[i / 8] ^= u8(1 << (i % 8)); bool good = read_C(cb, C2); good = good && holds(C2, F, int(i / 8 / 32)); cb[i / 8] ^= u8(1 << (i % 8)); turned++; seen += !good; }
        ROW("counter: bits of C.marshal turned one at a time, each exit=125", seen, turned); turned = seen = 0;
        for (size_t i = 0; i < fb.size() * 8; i++) { fb[i / 8] ^= u8(1 << (i % 8)); bool good = read_F(fb.data(), fb.size(), F2); good = good && holds(C, F2, int(i / 8 / 39)); fb[i / 8] ^= u8(1 << (i % 8)); turned++; seen += !good; }
        ROW("counter: bits of F turned one at a time, each exit=125", seen, turned);
    }
    return rc;
}
