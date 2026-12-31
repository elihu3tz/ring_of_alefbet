#!/usr/bin/env python3
"""pi_2pi.py pi|2pi <mos> [off]: one ring, two modes. A simulation, no physical measurement.
Owner, 2026-12-31T01:50:08Z: "נסו במוד pi ו2pi במקביל / pi זה קשת fet ואול 2pi mos"
Owner, cad-els/flow.params: "הזרם נשאר 1mA"; "כל קשת ln2 היא מפורמט fet והיא מחברת בין שני mos אבל כל mos מחבר גם 2 קשתות"
Values from plumbing/plumb.py cir(): vbit=ln2, ron=0.025, rbit=1000*ln2-0.025, Vring=n*vbit, fet level=1 vto=1 kp=10, gate 5 V.
Our reading: mode pi builds the ring arc by arc, one fet each. Mode 2pi builds it mos by mos, each holding the near half of its two arcs.
off: one element (an arc in pi, a mos in 2pi) is closed, 1e12 ohm in place of its fet.
Owner, 01:51:58Z: "מעולה, אחד בסיס 85 ושני 16/15". Our reading, by the order of his words: pi writes in base 85, 2pi in base 16 with status in base 15.
Base 85: the alphabet of ring-map/base85.asm (RFC 1924), "כשהels בבסיס 85". 16/15: "זה מתאים לבסיס 16 כשבסיס 15 (status) זה עם חפיפות בסיס בגבול": each byte is two digits of 16 and one of 15, byte mod 15.
What is written: marshal of every arc (mos, next mos, nA). The two modes meet when the decoded bytes are the same.
decode: pi_2pi.py meet <file pi> <file 2pi>"""
import base64, cmath, hashlib, marshal, math, os, subprocess, sys, tempfile
D15 = "0123456789abcde"
status = lambda b: "".join(D15[x % 15] for x in b)
c = lambda *x: print("CHNK|" + "|".join(map(str, x)))
if sys.argv[1] == "meet":
    # the alphabet of base 85 holds "|", the separator of CHNK, so the packet is cut from both ends of its line
    f = lambda p: [x.rstrip("\n").split("|", 3)[3].rsplit("|", 3)[0] for x in open(p) if x.startswith("CHNK|write|")][0]
    b = base64.b85decode(f(sys.argv[2])); h, st = f(sys.argv[3]).split("/"); g = bytes.fromhex(h)
    e = lambda x: "==" if x else "!="
    c("meet", "arcs=%d" % len(marshal.loads(b)), "85 " + e(b == g) + " 16", "status15 " + e(status(b) == st), "md5=%s" % hashlib.md5(b).hexdigest(), "sha256=%s" % hashlib.sha256(b).hexdigest())
    i = next(k for k, x in enumerate(g) if x & 15 == 0); t = bytearray(g); t[i] |= 15                    # one digit 0 -> F
    j = next(k for k, x in enumerate(g) if x & 15 == 1); u = bytearray(g); u[j] += 1                     # one digit 1 -> 2
    c("meet", "digit 0->F", "16 " + e(bytes(t) == b), "15 " + e(status(t) == st), "digit 1->2", "16 " + e(bytes(u) == b), "15 " + e(status(u) == st))
    try: base64.b85decode("~~~~~"); r = "read"
    except ValueError: r = "refused"
    c("meet", "~~~~~ in base 85", r); sys.exit(0 if b == g and status(b) == st else 125)
mode, n, off = sys.argv[1], int(sys.argv[2]), len(sys.argv) > 3
LN2 = math.log(2); RBIT = 1000 * LN2 - 0.025
node = lambda k: "0" if k % n == 0 else "m%d" % (k % n)
# the source sits in mos 0: its far side is node s
L = ["* ring mode=%s mos=%d" % (mode, n), ".options reltol=1e-6 abstol=1e-13 vntol=1e-9 gmin=1e-13", "Vring s 0 dc %.15g" % (n * LN2)]
prt = ["vring#branch"]
start = lambda k: "s" if k == 0 else node(k)
def fet(t, a, b, r, kp, on):
    if off:                                                  # ngspice finds no point for a fet with vgs=0 in this ring, so with off= every fet is its resistance: 0.025 (0.0125 a half), 1e12 when closed
        L.extend(["V%s %s %sa dc 0" % (t, a, t), "R%s %sa %s %.15g" % (t, t, b, r + 0.25 / kp if on else 1e12)]); prt.append("v%s#branch" % t); return
    L.extend([".model f%s nmos (level=1 vto=1 kp=%g)" % (t, kp), "V%s %s %sa dc 0" % (t, a, t), "R%s %sa %sb %.15g" % (t, t, t, r),
              "M%s %sb %sg %s %s f%s w=1 l=1" % (t, t, t, b, b, t), "VG%s %sg %s dc %d" % (t, t, b, 5 if on else 0)])
    prt.append("v%s#branch" % t)
if mode == "pi":
    for k in range(n): fet("a%d" % k, start(k), node(k + 1), RBIT, 10, not (off and k == n // 2))
else:
    for k in range(n):                                       # mos k: arc k-1 comes in at e(k-1), arc k goes out at e(k)
        on = not (off and k == n // 2)
        fet("o%d" % k, start(k), "e%d" % k, RBIT / 2, 20, on)
        k1 = (k + 1) % n; fet("i%d" % k1, "e%d" % k, node(k1), RBIT / 2, 20, not (off and k1 == n // 2))
with tempfile.TemporaryDirectory() as d:
    out = os.path.join(d, "o")
    open(os.path.join(d, "r.cir"), "w").write("\n".join(L + [".control", "set numdgt=12", "op"] + ["print %s >> %s" % (p, out) for p in prt] + ["quit 0", ".endc", ".end"]) + "\n")
    p = subprocess.run(["ngspice", "-b", "r.cir"], cwd=d, capture_output=True, text=True)
    if not os.path.exists(out): sys.exit("ngspice gave no output\n" + p.stdout[-800:] + p.stderr[-800:])
    val = [float(x.split("=")[1]) for x in open(out) if "=" in x]
assert len(val) == len(prt)
cur = val[1:]; lo, hi = min(cur) * 1e3, max(cur) * 1e3
turn = math.pi if mode == "pi" else 2 * math.pi
z = cmath.exp(1j * turn * n).real
c(mode, "element=" + ("arc fet" if mode == "pi" else "mos"), "n=%d" % n, "off=1" if off else "off=0", "fets=%d" % len(cur), "I=%.6f..%.6fmA" % (lo, hi), "1mA " + ("==" if abs(lo - 1) < 1e-4 and abs(hi - 1) < 1e-4 else "!="),
  "sum=%d*pi" % (n if mode == "pi" else 2 * n), "e^(i*sum)=%+d" % round(z))
if mode == "2pi": c(mode, "node law", "max|in-out|=%.1eA" % max(abs(cur[2 * k - 1] - cur[2 * k]) for k in range(n)))
na = (lambda k: cur[k]) if mode == "pi" else (lambda k: (cur[2 * k] + cur[2 * k + 1]) / 2)      # 2pi: the arc out of mos k and into mos k+1
b = marshal.dumps([(k, (k + 1) % n, round(na(k) * 1e9)) for k in range(n)], 2)
w = base64.b85encode(b).decode() if mode == "pi" else b.hex() + "/" + status(b)
c("write", mode, w, "bytes=%d" % len(b), "base=%s" % ("85" if mode == "pi" else "16/15"), "chars=%d" % len(w))
