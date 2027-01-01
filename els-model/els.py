#!/usr/bin/env python3
"""els.py: the Python side of @els, and the comparison of the three.
Owner, 2026-12-29 03:09Z: "כשC זה מרשל וההפרש ממנו יכול להיות py וביחד איתו pyc"; earlier, in .githistory: "דווקא marshel אני אוהב, רק פייתון בעייתי".
03:13Z: "yml וymlc (שכבת הגבול) ממלאים אותו תפקיד כמו py וpyc פשוט את הגבול מודדים בpyaml" / "זה מתאים לבסיס 16 כשבסיס 15 (status) זה עם חפיפות בסיס בגבול, זה נצפה מהצד האלגברי לחלוטין כclipy עם dumps"; 03:15Z: "לשמור על בסיס 64 כשהels בבסיס 85".
Our reading (co-authored): F.yml = F in base 64 (YAML's own !!binary), F.ymlc = the same F in base 85, tied to F.yml by its sha256 as F.pyc is to F.py; its first and last lines are those of ymlc/spec.ymlc (ARCH: UINT8).
F.clipy = the algebraic side alone: whole numbers and fractions, json.dumps, utf-8; schema of ring-of-ma DELTA/MA-METER-001.clipy. Status words: order/bit15.py as it is.
F.pyc is tied to F.py by the hash of its bytes (flags 3), as in ring-of-ma scripts/ma_marshal_verify.py. A .pyc belongs to one Python version: here 3.13.
  els.py make <dir>                      F.py -> F.pyc, F.yml, F.ymlc, F.clipy
  els.py read <dir> [py|yml]             C.marshal + F.pyc (py) or F.ymlc (yml) -> e^s, compared bit for bit
  els.py compare <dir> <els> <els_zig>   all of it, and one bit of F and one byte of the marshal changed on copies, each side run on them
Exit: 0 all as expected, 125 otherwise."""
import base64, hashlib, importlib.util, json, marshal, math, os, py_compile, shutil, struct, subprocess, sys, tempfile, types, yaml
from fractions import Fraction
sys.dont_write_bytecode = True
N, rc = 1440, 0
RAN, HIS, OURS = "ran=container", "root=$elihu3tz|env=$els", "co-authored"
def say(ok, *n, who=HIS):
    global rc
    rc = rc or (0 if ok else 125); print("CHNK|els|" + "|".join(n) + "|" + (who if ok else "exit=125") + "|" + RAN, flush=True)
def eq(name, got, want, side="Python", who=HIS): say(got == want, side, "%s|%s%s%s" % (name, got, "==" if got == want else "!=", want), who=who)
def bits(*z): return b"".join(struct.pack("<dd", v.real, v.imag) for v in z)
def exp_s(k): x = math.pi * k / N; return complex(math.cos(x), math.sin(x))
def log_s(k): x = math.pi * k / N; return complex(math.log(x), math.pi / 2)
def two(a, b): h = a - b; t = h - a; return h, (a - (h - t)) - (b + t)
def F_of(e, l): r, i = two(e.real, l.real), two(e.imag, l.imag); return complex(r[0], i[0]), complex(r[1], i[1])
def back(l, h, o): t = l + h; u = t - l; return t + (((l - (t - u)) + (h - u)) + o)
def els(l, f): return complex(back(l.real, f[0].real, f[1].real), back(l.imag, f[0].imag, f[1].imag))
def load(d, n):
    with open(os.path.join(d, n), "rb") as f: return f.read()
def pyc(d, out="F.pyc"):
    py_compile.compile(os.path.join(d, "F.py"), os.path.join(d, out), dfile="F.py", doraise=True, optimize=0, invalidation_mode=py_compile.PycInvalidationMode.CHECKED_HASH)
def pyc_F(d):
    """F out of F.pyc: header, the hash of F.py, then marshal.loads of the code and running it."""
    b = load(d, "F.pyc"); assert b[:4] == importlib.util.MAGIC_NUMBER and b[4:8] == b"\3\0\0\0" and b[8:16] == importlib.util.source_hash(load(d, "F.py"))
    code = marshal.loads(b[16:]); assert isinstance(code, types.CodeType); ns = {"__name__": "F"}; exec(code, ns); return ns["F"]
def make(d):
    pyc(d); f = pyc_F(d); wrap = lambda t, n: "".join("  " + t[i:i + n] + "\n" for i in range(0, len(t), n))
    y = "# F.yml: F = e^s-log(s), s=i*pi*C, C=k/1440; the bytes of F.py in base 64.\nF: !!binary |\n" + wrap(base64.b64encode(f).decode(), 100)
    c = ".WRITING: YMLC\n\nARCH: UINT8\n\nROOT: {}\n\nSOURCE: {file: F.yml, sha256: \"%s\"}\n\nMEASURED: {pyaml: \"%s\", python: \"%s\"}\n\nBASE: 85\n\nF: |\n%s\n.END: YMLC\n" % (hashlib.sha256(y.encode()).hexdigest(), yaml.__version__, sys.version.split()[0], wrap(base64.b85encode(f).decode(), 100))
    j = {"schema": "ring-of-ma/clipy/1", "state": "PROPOSED", "view": {"format": "clipy JSON UTF-8", "fields": ["C", "e^s", "base"]}, "C": ["%s" % Fraction(k, N) for k in range(1, N + 1)],
         "e^s": {"z": "z^%d=1" % (2 * N), "C=k/%d" % N: "z^k"}, "base": {"16": 16, "15": 15, "overlap": ["0", "F"], "255": "17*15", "64": "64^4=2^24", "85": "85^5=2^32+%d" % (85 ** 5 - 2 ** 32)}}
    for n, t in (("F.yml", y), ("F.ymlc", c), ("F.clipy", json.dumps(j, indent=1) + "\n")): open(os.path.join(d, n), "w", encoding="utf-8", newline="\n").write(t)
def ymlc_F(d):
    y = load(d, "F.yml"); c = yaml.safe_load(load(d, "F.ymlc").decode()); assert (c[".WRITING"], c["ARCH"], c["BASE"], c[".END"]) == ("YMLC", "UINT8", 85, "YMLC") and c["SOURCE"]["sha256"] == hashlib.sha256(y).hexdigest()
    f = base64.b85decode("".join(c["F"].split())); assert yaml.safe_load(y.decode())["F"] == f; return f
def bit15():
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "order", "bit15.py"); s = importlib.util.spec_from_file_location("bit15", p); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
def read(d, way="py"):
    try:
        C = marshal.loads(load(d, "C.marshal")); f = {"py": pyc_F, "yml": ymlc_F}[way](d); F = marshal.loads(f)
        assert marshal.dumps(C, 2) == load(d, "C.marshal") and marshal.dumps(F, 2) == f and [c[:2] for c in C] == [(k, N) for k in range(1, N + 1)] and len(F) == N
        G = [els(c[2], g) for c, g in zip(C, F)]
        n = sum(bits(g) == bits(exp_s(k)) for k, g in enumerate(G, 1)); w = sum(bits(*F_of(g, c[2])) == bits(*f2) and bits(c[2]) == bits(log_s(k)) for k, (g, c, f2) in enumerate(zip(G, C, F), 1))
    except Exception: say(False, "Python", "read", "the bytes are not the expected marshal"); return None, None
    side = {"py": "Python, F.pyc", "yml": "pyaml, F.ymlc"}[way]; eq("@els: log(s)+#F gives e^s bit for bit", n, N, side); eq("e^s-log(s) gives #F bit for bit", w, N, side); return C, F
def compare(d, cpp, zig):
    read(d, "yml"); C, F = read(d); own = [(k, N, log_s(k)) for k in range(1, N + 1)]; E = tuple(exp_s(k) for k in range(1, N + 1))
    size = lambda b: "%d bytes" % b
    for name, mine, theirs in (("C.marshal", marshal.dumps(tuple(own), 2), load(d, "C.marshal")), ("E.marshal", marshal.dumps(E, 2), load(d, "E.marshal")), ("F", marshal.dumps(tuple(F_of(e, o[2]) for e, o in zip(E, own)), 2), pyc_F(d))):
        eq("%s of Python and of C++, bytes that differ of %d" % (name, len(theirs)), sum(a != b for a, b in zip(mine, theirs)) + abs(len(mine) - len(theirs)), 0, side="Python and C++")
    with tempfile.TemporaryDirectory() as t: shutil.copy(os.path.join(d, "F.py"), t); pyc(t); eq("F.pyc made again from F.py, same bytes", load(t, "F.pyc") == load(d, "F.pyc"), True)
    X = Fraction; eq("as exact fractions, e^s-log(s)-F is 0", sum(X(getattr(e, p)) - X(getattr(o[2], p)) == X(getattr(f[0], p)) + X(getattr(f[1], p)) for e, o, f in zip(E, own, F) for p in ("real", "imag")), 2 * N)
    # C=k/1440 is a ratio, so e^(i*pi*C) is algebraic (z^2880=1); log(i*pi*C) has the part i*pi/2, which is transcendental: they never meet, and F is 0 for no k
    eq("F that is 0", sum(f[0] == 0 for f in F), 0)
    # |F| has one turning point: d|F|^2/dx=0, x=pi*C
    g = lambda x: (math.sin(x) - math.pi / 2) * math.cos(x) + (math.log(x) - math.cos(x)) * (math.sin(x) + 1 / x)
    s = [k for k in range(1, N) if (g(math.pi * k / N) < 0) != (g(math.pi * (k + 1) / N) < 0)]; eq("turning points of abs(F) for C from 0 to 1", len(s), 1, who=OURS); print("CHNK|els|Python|the turn: (pi/2-sin(x))*cos(x)=(log(x)-cos(x))*(sin(x)+1/x), x=pi*C|between C=%d/%d and C=%d/%d|%s|%s" % (s[0], N, s[0] + 1, N, OURS, RAN))
    # bases, and the algebraic side
    f = marshal.dumps(F, 2); j = json.loads(load(d, "F.clipy").decode(), parse_float=lambda t: 1 / 0); eq("F.clipy: json.loads and dumps again, no decimal in it, C as fractions", json.dumps(j, indent=1) + "\n" == load(d, "F.clipy").decode() and [Fraction(c) for c in j["C"]] == [Fraction(k, N) for k in range(1, N + 1)], True, "clipy", OURS)
    over = [(a, b) for a in range(16) for b in range(a) if a % 15 == b % 15]; eq("the hex digits that meet in base 15", ["%X,%X" % (b, a) for a, b in over], ["0,F"], "base 16 and 15", OURS)
    eq("codes with no value: base 64, 4 digits", 64 ** 4 - 2 ** 24, 0, "base 64 and 85", OURS); eq("codes with no value: base 85, 5 digits", 85 ** 5 - 2 ** 32, 142085829, "base 64 and 85", OURS)
    print("CHNK|els|base 64 and 85|F: %d bytes, %d digits in base 64, %d in base 85|%s|%s" % (len(f), len(base64.b64encode(f)), len(base64.b85encode(f)), OURS, RAN))
    # the two ways, py and yml, as two $status in the words of bit15.py
    B, me = bit15(), os.path.abspath(__file__); st = lambda t: [subprocess.run([sys.executable, me, "read", t, w], stdout=subprocess.DEVNULL).returncode for w in ("py", "yml")]
    def word(name, t, want):
        a, b = st(t)
        for c in (0, 1): p = B.write(a, b, 255, c); r = B.read(p); print("CHNK|status|%s|$status py=%d, yml=%d|%04X %04X|bit=%s|%s|%s" % (name, a, b, *p, r[0], r[1], RAN), flush=True); globals()["rc"] = rc or (0 if r == (c, want) else 125)
    word("as written", d, "closed")
    for cmd in ([cpp, "read"], [cpp, "counter"], [zig]): sys.stdout.flush(); r = subprocess.run(cmd + [d]); globals()["rc"] = rc or r.returncode
    # counter cases on copies: each side runs whole on the changed bytes
    at = load(d, "F.pyc").find(f); assert at > 0
    for name, file, i, m in (("one bit of F turned, C=720/1440", "F.pyc", at + 5 + 39 * 719 + 5 + 1 + 17, 1), ("one byte of C.marshal changed, C=720/1440", "C.marshal", 5 + 32 * 719 + 16, 0xff), ("one byte of C.marshal changed, a type byte", "C.marshal", 5, 0xff), ("a base 85 code with no value in F.ymlc", "F.ymlc", None, 0), ("one digit of F.ymlc changed", "F.ymlc", -40, 1)):
        with tempfile.TemporaryDirectory() as t:
            for n in ("C.marshal", "E.marshal", "F.py", "F.pyc", "F.yml", "F.ymlc"): shutil.copy(os.path.join(d, n), t)
            b = bytearray(load(t, file)); (b.__setitem__(slice(b.index(b"\nF: |\n") + 8, b.index(b"\nF: |\n") + 13), b"~~~~~") if i is None else b.__setitem__(i, b[i] ^ m)); open(os.path.join(t, file), "wb").write(b)
            for side, cmd in (("C++", [cpp, "read", t]), ("Python", [sys.executable, os.path.abspath(__file__), "read", t, "yml" if file == "F.ymlc" else "py"]), ("Zig", [zig, t])):
                e = subprocess.run(cmd, stdout=subprocess.DEVNULL).returncode; rc2 = 0 if e == 125 else 125; globals()["rc"] = rc or rc2; print("CHNK|counter|%s|%s|exit=%d|%s" % (side, name, e, RAN), flush=True)
            if file != "C.marshal": word(name, t, "stops")
    print("CHNK|els|exit=%d|%s" % (rc, RAN))
if __name__ == "__main__":
    if sys.version_info[:2] != (3, 13): sys.exit("F.pyc here is of Python 3.13, this is %d.%d" % sys.version_info[:2])
    {"make": make, "read": read, "compare": compare}[sys.argv[1]](*sys.argv[2:]); sys.exit(rc)
