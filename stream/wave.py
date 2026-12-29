#!/usr/bin/env python3
"""wave.py: a logistic wave between 0 and 1 on pi cycles, locked to UTC. Owner, 2026-12-29 01:44-01:46Z: "בדוק אולי מחזורי pi בין 0 ל1 בגל לוגיסטי", "consol.log שמדווח בזמן אמת על הגל", "בזמן אמת בצמוד לשעון כמו utc", "נסה 24/25 מחזורי pi בשניה".
  w = 1/(1+e^-D): the logistic amp of the namespace, ring/load.py camp(D) "the amplitude 1|(1+e^-D) of the node itself".
  Our reading: D = -K*cos(theta), so 0->pi goes up from 0 to 1 and pi->2pi comes back; K = ln(rbit/ron) of the plumbing's own arc.
  theta comes from UTC alone, by integers: (ms since 1970 * rate) mod 2 pi cycles. No history: any start lands on the same phase.
Coupled to e^s = log(s) ("אם כן צמד את זה", 01:50Z; "log(s) זה הערכה לצד השני מעבר לגבול אבל בחפיפת גבול", 01:51Z): D = e^s - log(s) as ring/load.py EC and
  ring/node.py LC read them, the angle in (0, pi]. On the reals e^s sits on the boundary pi and log(s) across it, so D = -e^s - log(s) and one pi is counted twice.
  D falls from +inf to -inf, so every phase has exactly one real s; e^s = -log(s) at s=0.269874, D=0, w=1/2, theta=pi/2 and 3pi/2.
The rest ("אפשר להניע אצלהם את השגיאה ואז אתה שומר על השיווין", 01:52Z): what the value lacks is carried by 22 letters (simulated here, nothing is sent), as in ring/load.py
  "its sum never changes". Never computed as target - value, which would always close: for the wave it is 1/(1+e^D), for the current the voltage left on the fets / rbit.
Labels, literal: co-authored = our reading, read from the boundary; env=$els = the boundary; ran = where the process ran.
Rates are in pi cycles per second: hour = 1/1800 (the minute hand of clk_unified.trig), 24 and 25.
  wave.py live <hour|24|25> <seconds> <step ms> <dir> [--cir ring.cir]   writes <dir>/console.log as it runs, in the form of telemetry/log2console.py, and samples.csv
Each value is computed from the formula at the intended instant; with --cir ngspice also solves the ring at that value of the source, every line."""
import datetime as dt, math, os, re, subprocess, sys, time
from fractions import Fraction
RBIT, RON = 1000 * math.log(2), 1 / (10 * (5 - 1)); K = math.log(RBIT / RON)
RATES = {"hour": Fraction(1, 1800), "24": Fraction(24), "25": Fraction(25)}
def phase(ns, rate):
    """phase in pi, in [0, 2): exact integer arithmetic on the UTC nanoseconds."""
    a, m = ns * rate.numerator, 2 * rate.denominator * 10**9
    return (a % m) / (rate.denominator * 10**9)
def wave(p): return 1 / (1 + math.exp(K * math.cos(math.pi * p)))
def s_of(p):
    """the real s with -(e^s) - log(s) = D(p): bisection on log(s), down to the last bit."""
    D = -K * math.cos(math.pi * p); lo, hi = -40.0, 4.0
    while True:
        m = (lo + hi) / 2
        if m in (lo, hi): return math.exp(m)
        lo, hi = (m, hi) if -math.exp(math.exp(m)) - m > D else (lo, m)
def camp(D): return 1 / (1 + math.exp(-D))
LETTERS = "אבגדהוזחטיכלמנסעפצקרשת"
def carry(rest, p):
    """the rest over the 22 letters, each on its own phase p + k/11: opposite letters give f(D)+f(-D)=1, so the 22 waves always sum to 11."""
    return [rest * wave(p + k / 11) / 11 for k in range(22)]
def closes(value, parts, target, tol=1e-12): return abs(value + math.fsum(parts) - target) <= tol * max(1.0, abs(target))
def stamp(ns, d=3): return dt.datetime.fromtimestamp(ns // 10**9, dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%S") + (".%0*d" % (d, ns % 10**9 // 10**(9 - d)) if d else "") + "Z"
def spice(cir, w, tmp):
    s = re.sub(r"(?m)^Vring m0 0 dc \{(\d+)\*vbit\}", lambda m: "Vring m0 0 dc {%s*vbit*%.15g}" % (m[1], w), cir); names = re.findall(r"^print (\S+) >>", s, re.M)
    n = (len(names) - 1) // 2; F = ["v(%s%db,%s%dc) v(%s%dd%s)" % (b, k, b, k, b, k, ",m%d" % (k + 1) if k + 1 < n else "") for k in range(n) for b in "pq"]
    s = s[:s.index(".control")] + ".control\nset numdgt=12\nop\n" + "".join("print %s\n" % x for x in names + F) + "quit 0\n.endc\n.end\n"
    f = os.path.join(tmp, "w%d.cir" % os.getpid()); open(f, "w").write(s); o = subprocess.run(["ngspice", "-b", f], capture_output=True, text=True).stdout
    v = {k: float(x) for k, x in re.findall(r"(\S+)#branch = (\S+)", o)}; f = [float(x) for x in re.findall(r"v\([^)]*\) = (\S+)", o)]; rb = float(re.search(r"rbit=([\d.]+)", s)[1])
    return [1000 * (v["vp%d" % i] + v["vq%d" % i]) for i in range(n)], [1000 * sum(f[4 * i:4 * i + 4]) / (2 * RBIT) for i in range(n)]   # rest: against the resistor the target was set by
def live(name, seconds, step, out, cir=None):
    rate = RATES[name]; os.makedirs(out, exist_ok=True); job = "wave"; src = open(cir).read() if cir else None
    con = open(os.path.join(out, "console.log"), "w", encoding="utf-8"); raw = open(os.path.join(out, "wave.chnk.log"), "w", encoding="utf-8")
    def say(ns, text):
        con.write("%s  %s   %s\n" % (job, stamp(ns, 0), text)); con.flush(); raw.write("%s %s\n" % (stamp(ns, 7), text)); raw.flush()
    st = step * 10**6; t = (time.time_ns() // 10**9 + 1) * 10**9; end = t + seconds * 10**9; rec = []; late = []
    con.write("== container · %s · %s ==\n" % (stamp(t, 0), job))
    turn = []   # the second just finished: what the process itself read
    while t < end:
        d = t - time.time_ns()
        if d > 0: time.sleep(d / 1e9)
        now = time.time_ns(); p = phase(t, rate); w = wave(p); late.append(now - t)
        whole = t % 10**9 == 0
        if whole:
            s = s_of(p); e, l = -math.exp(s), math.log(s)
            rest = camp(-(e - l)); part = carry(rest, p); cur = "|rest on 22 letters=%.9f, w+rest %s" % (math.fsum(part), "==1" if closes(w, part, 1) else "!=1 exit=125")
            if src: a, b = spice(src, w, out); g = max(abs(x + y - w) for x, y in zip(a, b)); cur += "|I=%.9fmA rest=%.9fmA, I+rest %s w*1mA (ngspice, %d arcs)" % (a[0], b[0], "==" if g < 1e-7 else "!= exit=125", len(a))
            if turn: x = [v > .5 for v in turn]; cur += "|last second: pi cycles=%d, min=%.6f max=%.6f" % (sum(a != b for a, b in zip(x, x[1:])) , min(turn), max(turn))
            turn = turn[-1:]
            say(now, "CHNK|wave|rate=%s pi/s|utc=%s|phase=%.6fpi|w=%.6f|s=%.6f e^(s+i pi)=%.6f log(s)=%.6f w(s)=%.6f|late=%.3fms%s" % (name if name != "hour" else "1/1800", stamp(t), p, w, s, e, l, camp(e - l), max(late) / 1e6, cur) + "|co-authored|env=$els|ran=container"); late = []
        if step < 1000: turn.append(wave(phase(now, rate)))
        rec.append((t, now)); t += st
    con.write("\n"); con.close(); raw.close()
    with open(os.path.join(out, "samples.csv"), "w") as f:
        f.write("intended_ns,read_ns\n"); f.writelines("%d,%d\n" % r for r in rec)
if __name__ == "__main__":
    a = sys.argv[1:]; cir = a[a.index("--cir") + 1] if "--cir" in a else None
    live(a[1], int(a[2]), int(a[3]), a[4], cir)
