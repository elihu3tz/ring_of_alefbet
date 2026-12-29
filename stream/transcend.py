#!/usr/bin/env python3
"""transcend.py: C in the logistic wave, written in transcendental form only. Owner, 2026-12-29:
  01:58Z "לא צריך עשרוני, רשום טרנסצדנטי בלבד / e^i*pi*C=i*pi*C=log(i*pi*C) / שC נע בין 0 ל1 והוא גם ייצוג של שכבת הגבול אבל לא רק, כי תמיד יש שגיאה"
  02:00Z "שים לב ש1 זה אנפליטודה" / "המחזור הוא pi" / "האמפליטודה מתקנת דינמית את השגיאה"
  02:02Z "זה לא בדיוק מתוקן כי זה גם pi וגם 2pi / זו השגיאה"
Every row is a string; the string itself is evaluated to 60 digits, and only == or != is written.
Read as e^(i*pi*C) (our reading: (e^i)*pi*C would need e^i = i). return.cells of the namespace: "s=u: the fixed point s=log(s), e^s=s=log(s)|fp=e^(iπ)·W_k(e^(iπ)), one per Lambert branch k", so s = i*pi*C.
Both periods, in the namespace: ring/load.py EC "A fold of one pi is a half turn (a sign), kept as the half turn it is, not undone"; camp "the amplitude 1|(1+e^-D) of the node itself, complex (was 1|(1+e^-|D|))":
  D has a sign and closes on 2*pi, |D| is the size alone and closes on pi. "complex": the amplitude has a phase.
Our reading (co-authored): D = -log(40000*log(2))*cos(theta), so C(theta) = 1/(1+(40000*log(2))^cos(theta)); 40000*log(2) = rbit/ron of the plumbing's arc; theta from UTC, 3600 s to 2*pi.
A stands where 1 stood: A*e^(i*pi*C) = i*pi*C, log(i*pi*C/A) = i*pi*C. Size only: A = pi*C. With its phase: A = pi*C*e^(i*(pi/2-pi*C)).
Labels ("כל מה שמתוכנת לפי מה שניסחתי ועבר מבחן זה $elihu3tz בשורש", "לכתוב $els על מה שקשור לגבול", 02:02Z), literal text: root=$elihu3tz a row in the owner's formulation that passed its check;
  env=$els a row of the boundary; co-authored a reading of ours, read from the boundary ("מה שהוא קריאה שלך אבל אתה קורא מהגבול זה co-authored כי זה סביבת ubuntu אבל תפעול שלי", 02:04Z); ran= where the process ran. A counter row carries its exit alone.
  transcend.py check | transcend.py live <seconds> <dir>"""
import os, re, sys, time
from fractions import Fraction as F
import mpmath as mp, numpy as np
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import wave as W
mp.mp.dps = 60; TOL = mp.mpf(10) ** -45
NS = {"log": mp.log, "cos": mp.cos, "sin": mp.sin, "pi": mp.pi, "I": mp.mpc(0, 1), "exp": mp.exp, "W": lambda z, k=0: mp.lambertw(z, int(k.real)), "sqrt": mp.sqrt, "tan": mp.tan, "arg": mp.arg, "abs": abs, "N": mp.mpf}
def num(t): return eval(re.sub(r"(?<![\w.])(\d+)(?![\w.])", r"N(\1)", t.replace("^", "**")), {"__builtins__": {}}, dict(NS, pi=+mp.pi))
rc = 0; HIS, OURS, ELS, RAN = "root=$elihu3tz", "co-authored", "env=$els", "ran=" + os.environ.get("RAN", "container")
sign = lambda ok: "==" if ok else "!="
def same(a, b): return bool(abs(num(a) - num(b)) < TOL)
def say(ok, *n, who=HIS, els=True, out=None):
    global rc
    rc = rc or (0 if ok else 125); s = "CHNK|" + "|".join(n) + ("|%s%s" % (who, "|" + ELS if els else "") if ok else "|exit=125") + "|" + RAN; print(s, flush=True) if out is None else out.append(s)
def row(*n, a, b, want=True, **k): ok = same(a, b); say(ok == want, *n, "%s %s %s" % (a, sign(ok), b), **k)
def counter(*n, closes): e = 0 if closes else 125; globals()["rc"] = rc or (0 if e == 125 else 1); print("CHNK|counter|" + "|".join(n) + "|exit=%d|%s" % (e, RAN), flush=True)
def ang(n, d=1800): f = F(n, d); return "0" if f == 0 else ("pi" if f == 1 else "pi*%d" % f.numerator if f.denominator == 1 else "%spi/%d" % ("" if f.numerator == 1 else "%d*" % f.numerator, f.denominator))
B = "(40000*log(2))"
def D(t): return "-log%s*cos(%s)" % (B, t)
def C(t): return "1/(1+%s^cos(%s))" % (B, t)
def Csize(t): return "1/(1+%s^(-abs(cos(%s))))" % (B, t)
rexp = lambda c: "(2*sin(pi*%s/2)^2-1+I*(pi*%s-sin(pi*%s)))" % (c, c, c)
rlog = lambda c: "(-log(pi*%s)+I*pi*(%s-1/2))" % (c, c)
Asize = lambda c: "(pi*%s)" % c
Aphase = lambda c: "(pi*%s*exp(I*(pi/2-pi*%s)))" % (c, c)
left = lambda c: "I*(pi/2-pi*%s)" % c
def amp(A, c): return same("%s*exp(I*pi*%s)" % (A, c), "I*pi*%s" % c), same("log(I*pi*%s/%s)" % (c, A), "I*pi*%s" % c)
def closes(c): return same("exp(I*pi*%s)+%s" % (c, rexp(c)), "I*pi*%s" % c) and same("log(I*pi*%s)+%s" % (c, rlog(c)), "I*pi*%s" % c)
def peaks(ns, rate):
    """the FFT peak of the wave with its sign and of its size, over the instants given (whole seconds of them): in Hz, exact bins."""
    c = np.cos(np.pi * np.array([W.phase(int(n), rate) for n in ns])); T = F(round((ns[-1] - ns[0]) / 1e6) + round((ns[1] - ns[0]) / 1e6), 1000); out = []
    for x in (1 / (1 + np.exp(W.K * c)), 1 / (1 + np.exp(-W.K * np.abs(c)))): a = np.abs(np.fft.rfft(x)); out.append(F(1 + int(np.argmax(a[1:]))) / T)
    return out
def check():
    s = lambda k: "I*W(-1,%s)/pi" % k
    NS["W"] = lambda z, k: mp.lambertw(z, int(mp.re(k)))
    for k in ("-1", "0"):
        c = "(%s)" % s(k); row("C", "k=" + k, a="exp(I*pi*%s)" % c, b="I*pi*%s" % c); row("C", "k=" + k, a="log(I*pi*%s)" % c, b="I*pi*%s" % c)
        inside = 0 < mp.re(num(c)) < 1; say(inside == (k == "-1"), "C", "k=" + k, "real part %s" % ("between 0 and 1" if inside else "outside 0..1"))
    c = "(%s)" % s("-1"); row("C", "its two parts", a="arg(I*pi*%s)/pi-I*log(abs(pi*%s))/pi" % (c, c), b=c)
    row("real C", "C=1/pi", "always a rest", a=rlog("(1/pi)"), b="-I*(pi/2-1)"); row("real C", "C=1/2", "always a rest", a=rexp("(1/2)"), b="I*(pi/2-1)")
    for c in ("(1/pi)", "(1/2)", "(1/3)", "(2/3)", "(1/6)"): row("real C", "C=" + c, "A=1, no rest written", a="exp(I*pi*%s)" % c, b="I*pi*%s" % c, want=False)
    x = mp.findroot(lambda x: x * mp.tan(x / 2) - 1, 1.3); say(abs(1 - x * x) > TOL, "real C", "smallest rest", "x*tan(x/2)=1, x=pi*C, rest=abs(1-x^2)/sqrt(1+x^2) != 0")
    # the two periods
    row("pi and 2pi", "the sign at the boundary C=1", a="exp(I*pi)", b="-1")
    c = "(1/3)"; row("pi and 2pi", "after pi: the sign is turned", a="exp(I*pi*(%s+1))" % c, b="-exp(I*pi*%s)" % c); row("pi and 2pi", "after pi: the size is back", a="abs(exp(I*pi*(%s+1)))" % c, b="abs(exp(I*pi*%s))" % c); row("pi and 2pi", "after 2pi: the sign is back too", a="exp(I*pi*(%s+2))" % c, b="exp(I*pi*%s)" % c)
    P = [ang(i, 60) for i in range(120)]; turn = lambda t, n: ("%s+%s" % (t, n)); every = lambda f: all(f(t) for t in P); q = lambda t: "(%s)" % C(t); near = lambda a, b: bool(abs(a - b) < TOL)
    V = {t: num(C(t)) for t in P}; Z = {t: num(C(turn(t, "pi"))) for t in P}
    for n, f, r in (("D(theta+pi) == -D(theta)", D, -1), ("abs(D) closes on pi", lambda t: "abs(%s)" % D(t), 1)): ok = every(lambda t: near(num(f(turn(t, "pi"))), r * num(f(t)))); say(ok, "wave", "120 points of 2pi", n if ok else n + " !=", who=OURS, els=False)
    ok = every(lambda t: near(num(D(turn(t, "2*pi"))), num(D(t)))); say(ok, "wave", "120 points of 2pi", "D closes on 2pi", who=OURS, els=False)
    row("wave", "D at pi", a=D("pi"), b="-(%s)" % D("0"), who=OURS, els=False)
    ok = every(lambda t: near(Z[t], 1 - V[t])); say(ok, "wave", "120 points of 2pi", "C(theta+pi) %s 1-C(theta)" % sign(ok), who=OURS)
    row("wave", "layer at 0", a=C("0"), b="1/(1+40000*log(2))", who=OURS); row("wave", "layer at pi", a="1-" + C("pi"), b="1/(1+40000*log(2))", who=OURS); row("wave", "0 is not reached", a=C("0"), b="0", want=False, who=OURS); row("wave", "1 is not reached", a=C("pi"), b="1", want=False, who=OURS)
    # the error itself has both periods
    half, pi = mp.mpf(1) / 2, +mp.pi; R = lambda c: pi * (half - c)
    ok = every(lambda t: near(R(Z[t]), -R(V[t]))); say(ok, "error", "A=pi*C, what is left is i*(pi/2-pi*C)", "120 points", "error(theta+pi) %s -error(theta)" % sign(ok)); ok = every(lambda t: near(abs(R(Z[t])), abs(R(V[t])))); say(ok, "error", "120 points", "its size closes on pi")
    ok = every(lambda t: near(R(num(C(turn(t, "2*pi")))), R(V[t]))); say(ok, "error", "120 points", "with its sign it closes on 2pi")
    for c in ("(1/3)", "(2/3)"): row("error", "A=pi*C", "C=" + c, a="log(I*pi*%s/%s)-I*pi*%s" % (c, Asize(c), c), b=left(c))
    row("error", "from C=0 to C=1 it turns by one pi, the sign", a="(pi/2-pi*0)-(pi/2-pi*1)", b="pi")
    # the amplitude carries the sign
    pts = [("(%s)" % C(t), t) for t in P]; ph = [amp(Aphase(c), c) for c, _ in pts]; sz = [t for c, t in pts if all(amp(Asize(c), c))]
    say(all(a and b for a, b in ph), "A", "A=pi*C*e^(i*(pi/2-pi*C))", "120 points of 2pi", "A*e^(i*pi*C) == i*pi*C", "log(i*pi*C/A) == i*pi*C"); say(sz == ["pi/2", "3*pi/2"], "A", "A=pi*C", "both sides == only at theta=" + ",".join(sz), "there C=1/2, A=pi/2")
    c = "(1/3)"; u = lambda c: "%s/abs(%s)" % (Aphase(c), Aphase(c)); n = "(%s+1)" % c
    row("A", "over pi the direction of A turns to -A", a=u(n), b="-" + u(c)); row("A", "and closes the sign of e^(i*pi*C)", a="%s*exp(I*pi*%s)" % (Aphase(n), n), b="I*pi*%s" % n)
    row("A", "past the boundary log is off by a whole 2pi", a="log(I*pi*%s/%s)-I*pi*%s" % (n, Aphase(n), n), b="-2*pi*I"); row("A", "at the boundary C=1, angle in (0,pi]", a="log(I*pi/%s)" % Aphase("1"), b="I*pi")
    a, A, e = mp.mpc(1), num(Aphase(c)), num("exp(I*pi*%s)" % c); t = num("I*pi*%s" % c)
    for k in range(8): a += (t - a * e) / e / 2
    say(near(a, A + (1 - A) / 2 ** 8) and not near(a, A), "A", "dynamic", "A_0=1, A_(n+1)=A_n+(i*pi*C-A_n*e^(i*pi*C))*e^(-i*pi*C)/2", "A_8 == A+(1-A)/2^8, A_8 != A")
    for name, w, z in (("A*(1+1/1000)", "(%s*1001/1000)" % Aphase(c), c), ("A without its phase", Asize(c), c), ("A=1", "1", c), ("past pi, A keeps its sign", "(-%s)" % Aphase(n), n)): counter(name, "C=" + z, closes=amp(w, z)[0])
    # the letters, the rests, the current
    ok = every(lambda t: closes("(%s)" % C(t))); say(ok, "rest", "A=1", "120 points", "value+rest %s target on both sides" % sign(ok))
    L = [num(C("pi/5+%s" % ang(k, 11))) for k in range(22)]; say(near(sum(L), 11), "letters", "sum of C(theta+k*pi/11), k=0..21 == 11"); c = "(%s)" % C("pi/5"); counter("letter ת left out", closes=near(num("exp(I*pi*%s)" % c) + num(rexp(c)) * sum(L[:-1]) / 11, num("I*pi*%s" % c)))
    src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "ring.65.cir")).read(); I, Q = W.spice(src, 1, "/tmp"); f = lambda v, t: abs(v / 65 - float(num(t))) < 1e-7
    say(f(sum(I), "40000*log(2)/(1+40000*log(2))") and f(sum(Q), "1/(1+40000*log(2))") and f(sum(I + Q), "1"), "current, ngspice", "I == 40000*log(2)/(1+40000*log(2)) mA", "rest on the fets == 1/(1+40000*log(2)) mA", "sum == 1 mA", who=OURS)
    for r in (24, 25): a, b = peaks([10**9 * 1000 + k * 10**6 for k in range(2000)], F(r)); say((a, b) == (F(r, 2), F(r)), "fft", "%d pi/s" % r, "with its sign: peak=%sHz" % a, "size alone: peak=%sHz" % b)
    print("CHNK|transcend|exit=%d|%s" % (rc, RAN))
def live(seconds, out):
    """per second one row of the wave (our reading) and one of C (the owner's formulation); every 2 seconds the FFT of 24 and 25 pi/s, from the instants the clock was really read."""
    os.makedirs(out, exist_ok=True); con = open(os.path.join(out, "console.log"), "w", encoding="utf-8"); t0 = (time.time_ns() // 10**9 + 1) * 10**9; con.write("== %s · %s · C ==\n" % (RAN[4:], W.stamp(t0, 0))); worst = 0; read = []
    for i in range(seconds * 500):
        t = t0 + i * 2 * 10**6; d = t - time.time_ns(); d > 0 and time.sleep(d / 1e9); now = time.time_ns(); read.append(now)
        if i % 500: continue
        worst = max(worst, now - t); th = ang(t // 10**9 % 3600); c = num(C(th)); e, u = mp.expj(mp.pi * c), mp.mpc(0, mp.pi * c); near = lambda a, b: bool(abs(a - b) < TOL); A = mp.pi * c * mp.expj(mp.pi / 2 - mp.pi * c); x, y = near(A * e, u), near(mp.log(u / A), u); c2 = num(C(th + "+pi")); z = near(mp.pi * (mp.mpf(1) / 2 - c2), -mp.pi * (mp.mpf(1) / 2 - c)); o = []
        say(near(c2, 1 - c), "wave", "theta=" + th, "C=" + C(th), who=OURS, out=o); say(x and y, "C", "A=pi*C*e^(i*(pi/2-pi*C))", "A*e^(i*pi*C) %s i*pi*C" % sign(x), "log(i*pi*C/A) %s i*pi*C" % sign(y), out=o); say(z, "error", "A=pi*C", "i*(pi/2-pi*C)", "at theta+pi %s with the sign turned" % sign(z), out=o)
        if len(read) > 1000:
            ns = np.array(read[-1001:-1])
            for r in (24, 25): a, b = peaks_read(ns, F(r)); say((a, b) == (F(r, 2), F(r)), "fft", "%d pi/s, the last 2 seconds" % r, "with its sign: peak=%sHz" % a, "size alone: peak=%sHz" % b, out=o)
            read = read[-1:]
        for s in o: con.write("C  %s   %s\n" % (W.stamp(t, 0), s))
        con.flush()
    con.write("\n"); con.close(); print("late at most %d microseconds, exit=%d" % (worst // 1000, rc))
def peaks_read(ns, rate):
    c = np.cos(np.pi * np.array([W.phase(int(n), rate) for n in ns])); return [F(1 + int(np.argmax(np.abs(np.fft.rfft(x))[1:])), 2) for x in (1 / (1 + np.exp(W.K * c)), 1 / (1 + np.exp(-W.K * np.abs(c))))]
if __name__ == "__main__": (live(int(sys.argv[2]), sys.argv[3]) if sys.argv[1] == "live" else check()); sys.exit(rc)
