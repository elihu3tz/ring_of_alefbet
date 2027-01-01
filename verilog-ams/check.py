#!/usr/bin/env python3
"""check.py <empty dir> [--landed console.log] [--els]: wave.vams run, and held against the wave as it runs in Python (../stream/stream.py), against a bundle that landed on the clock, and against counter cases.
  1 discrete   wave_shots in Icarus Verilog, the source as it is: md5 and sha2 of both forms of the console.log, an hour of it, and the ends of a month and of a leap February
  2 mixed      the whole circuit: the discrete module as it is (Verilator, d_cosim) inside ngspice, the continuous statements read one by one by va2cir.py; the steps come from the crossings of the wave
  3 continuous the wave at each step against its formula to 60 digits, the KVL, the error at theta+pi, the shots and the control bit read back from the voltages
  4 counter    one change in a copy of the source each time; the answer has to be 125
--landed is optional evidence: its rows name the bundle and its age. Up to 3 minutes old, when a bundle lands every 48 s, it counts in the exit; an older one is reported and does not count; a missing one is said to be missing.
The row fft is left out of 1: in the stream it reads the real clock, and here the time is simulated; its two peaks are computed in 3 from the voltages, in rows of their own.
Exit: 0 every pair equal and every counter case seen, 125 otherwise."""
import argparse, concurrent.futures as cf, hashlib, os, re, shutil, subprocess, sys, time
from fractions import Fraction as F
from pathlib import Path
sys.dont_write_bytecode = True; here = Path(__file__).resolve().parent; sys.path.insert(0, str(here.parent / "stream"))
p = argparse.ArgumentParser(); p.add_argument("out"); p.add_argument("--landed"); p.add_argument("--els", action="store_true"); a = p.parse_args(); os.environ["RAN"] = ".els" if a.els else "container"
import numpy as np, stream as S, wave_fire as M
T, SRC, OUT, rc = S.T, (here / "wave.vams").read_text("utf-8"), Path(a.out).resolve(), 0; T0 = 1798512336; FRESH = 180; HIS, READ, UB = "root=$elihu3tz|env=$els", "root=$elihu3tz|co-authored|env=$els", "root=$elihu3tz|co-authored|env=ubuntu"
def say(ok, *n, who=READ):
    global rc
    rc = rc or (0 if ok else 125); print("CHNK|wave-ams|" + "|".join(map(str, n)) + "|" + (who if ok else "exit=125") + "|ran=" + os.environ["RAN"], flush=True)
def eq(*n, who=READ): *n, x, y = n; say(x == y, *n, "%s%s%s" % (x, "==" if x == y else "!=", y), who=who)
h = lambda t, k: hashlib.new(k, t.encode()).hexdigest()
TB = """`timescale 1s/1us
module tb; reg clk, turn; wire shot, ctl; wave_shots #(.T0(%d), .ELS(%d)) d(clk, turn, shot, ctl);
 initial begin clk = 1; #0.5 clk = 0; repeat (%d) begin #0.5 clk = 1; #0.5 clk = 0; end $finish; end
 initial begin turn = 0; forever begin #3 turn = 1; #3 turn = 0; end end
endmodule
"""
def run(*c, d, t=120): return subprocess.run(list(map(str, c)), cwd=d, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=t)
def discrete(name, t0, secs, src=SRC, els=a.els):
    d = OUT / name; d.mkdir(parents=True); (d / "wave.vams").write_text(src, "utf-8"); (d / "tb.v").write_text(TB % (t0, els, secs)); q = run("iverilog", "-gverilog-ams", "-DWAVE_DISCRETE", "-s", "tb", "-o", "w", "wave.vams", "tb.v", d=d)
    if q.returncode: raise SystemExit("iverilog exit=%d %s" % (q.returncode, q.stderr[-500:]))
    run("vvp", "w", d=d); return [(d / f).read_text("utf-8") for f in ("console.log", "console.live.log")]
def python(t0, secs, form): return "".join(S.label(l, form) for s in range(t0 + 1, t0 + secs + 1) for l in S.rows(s))
def library(d):
    """wave_shots as a library for d_cosim, by ngspice's own script vlnggen; its shim of ngspice 42 frees the context of Verilator before the first step, so a copy of the shim keeps it."""
    d.mkdir(parents=True); shutil.copytree("/usr/share/ngspice/scripts/src", d / "src"); f = d / "src/verilator_shim.cpp"; x = f.read_text(); y = x.replace("const std::unique_ptr<VerilatedContext> contextp{new VerilatedContext};", "VerilatedContext *contextp = new VerilatedContext;").replace("contextp.get()", "contextp")
    f.write_text(y); (d / "wave_shots.v").write_text(SRC, "utf-8"); q = run("ngspice", "/usr/share/ngspice/scripts/vlnggen", "--", "-Wno-fatal", "-DWAVE_DISCRETE", "--top-module", "wave_shots", "-GT0=%d" % T0, "-GELS=%d" % a.els, "wave_shots.v", d=d, t=300)
    if not (d / "wave_shots.so").exists(): raise SystemExit("vlnggen exit=%d %s" % (q.returncode, q.stdout[-800:] + q.stderr[-800:]))
    return d / "wave_shots.so"
def mixed(name, so, src=SRC, secs=96):
    d = OUT / name; d.mkdir(parents=True); (d / "wave.vams").write_text(src, "utf-8"); shutil.copy(so, d / "wave_shots.so"); q = run(sys.executable, "-B", here / "va2cir.py", "wave.vams", T0, secs, "./wave_shots.so", "wave.cir", d=d); (d / "lines.chnk").write_text(q.stdout, "utf-8")
    if q.returncode: return d, q.returncode, None
    r = run("ngspice", "-b", "wave.cir", d=d); w = d / "wave.dat"
    if r.returncode or not w.exists(): raise SystemExit("ngspice exit=%d %s" % (r.returncode, r.stdout[-500:] + r.stderr[-500:]))
    n = re.findall(r"v\((\w+)\)", w.open().readline()); x = np.loadtxt(w, skiprows=1); return d, 0, dict(zip(["t"] + n, x.T))
def judge(v, secs=96):
    """what the voltages say, as pairs (name, ok, text, label)"""
    t = v["t"]; at = lambda n, s: float(v[n][int(np.argmin(np.abs(t - s)))]); st = range(1, secs + 1); o = []; add = lambda n, ok, x="", who=HIS: o.append((n, bool(ok), x, who)); pi = np.pi
    on = max(abs(float(t[int(np.argmin(np.abs(t - s)))]) - s) for s in st); add("steps", on < 1e-9, "a solution on each of %d steps" % secs, READ)
    g = max(abs(at("va", s) - float(T.num(T.C(T.ang(S.where(s)[1], 3))))) for s in st); add("wave", g < 1e-12, "V(VA) == 1/(1+(40000*log(2))^cos(theta)) at %d steps of pi/3" % secs); add("wave, decimal", g < 1e-12, "largest gap=%.1e" % g, UB)
    add("KVL", np.max(np.abs(v["va"] + v["vb"] - 1)) < 1e-12, "V(VA)+V(VB) == 1 at every point"); q = max(abs(at("va", s + 3) - at("vb", s)) for s in range(1, secs - 2)); add("swap", q < 1e-12, "V(VB) at theta == V(VA) at theta+pi")
    add("amplitude", np.max(np.abs(v["re"])) < 1e-9 and np.max(np.abs(v["im"] - pi * v["va"])) < 1e-9, "A*e^(i*pi*C) == i*pi*C at every point"); e = max(abs(at("err", s) + at("err", s + 3)) for s in range(1, secs - 2)); add("error", e < 1e-12, "i*(pi/2-pi*C) at theta+pi == with the sign turned")
    add("error", min(abs(at("err", s)) for s in st) > 1, "on the steps it is never 0"); r = lambda n: [float(t[i + 1]) for i in np.flatnonzero(np.diff((v[n] > .5).astype(int)) == 1)]; tu = r("turn"); add("branch", len(tu) == secs // 6 and all(abs(x - 6 * i - 3) < 1e-3 for i, x in enumerate(tu)), "one turn a cycle, at theta=pi: %d" % len(tu))
    val = [[int(at("shot", 6 * c + k + .25) > .5) for k in (1, 2, 4)] for c in range(secs // 6)]; val = [b[0] + 2 * b[1] + 4 * b[2] for b in val]; want = [S.value(T0 // 6 + c) for c in range(secs // 6)]; add("shots", val == want, "values read from V(SHOT) %s" % ",".join(map(str, val)))
    up = r("shot"); pl = sorted({F(round((x % 6) * 1e3), 6000) for x in up}); add("places", pl == [F(1, 6), F(1, 3), F(2, 3)] and len(up) == sum(bin(x).count("1") for x in want), "%d shots, all at %s of 2*pi" % (len(up), ", ".join(map(str, pl))))
    ct = [round(x, 3) for x in r("ctl")]; add("control", ct == [48.0 * i for i in range(1, secs // 48 + 1)] and all(S.xor(val[8 * i:8 * i + 7]) == val[8 * i + 7] for i in range(secs // 48)), "V(CTL) rises %d times, 48 s apart, XOR of 7 == value 8" % len(ct))
    u = np.arange(secs * 50) / 50; pk = [F(1 + int(np.argmax(np.abs(np.fft.rfft(np.interp(u, t, x)))[1:])), secs) for x in (v["va"], np.maximum(v["va"], v["vb"]))]; add("fft of the voltages, simulated time", tuple(pk) == S.WANT, "with its sign: peak=%sHz, size alone: peak=%sHz" % tuple(pk), UB); return o
cut = lambda s: "".join(l for l in s.splitlines(True) if "|fft|" not in l)
def sub(x, y): assert SRC.count(x) == 1, (SRC.count(x), x); return SRC.replace(x, y)
DIS = {"a shot moved from 1/3 to 1/2": ("run = (k == 1 || k == 2 || k == 4)", "run = (k == 1 || k == 3 || k == 4)"), "a shot turned": ("shot = ((v >> i) & 1) != 0", "shot = ((v >> i) & 1) == 0"), "the count one cycle away from UTC": ("v = (n + 1) % 8", "v = (n + 2) % 8"),
       "a control bit every 7 cycles": ("if (sec % 48 == 0)", "if (sec % 42 == 0)"), "a turn of the branch not counted": ("turns = turns + 1", "turns = turns"), "the angle left out of A": ("yy*$cos(PI/2 - yy); ai = yy*$sin(PI/2 - yy)", "yy; ai = 0.0")}
ANA = {"VA+VB is not VDD": ("<+ VDD - V(VA)", "<+ VDD - 0.9*V(VA)"), "a cycle of pi in place of 2*pi": ("theta = `M_TWO_PI*", "theta = `M_PI*"), "the turn at 0 in place of pi": ("sin(theta) < 0.0 ?", "sin(theta) > 0.0 ?"), "the shots on the node of the control bit": ("transition(VDD*ctl, 0, TR)", "transition(VDD*shot, 0, TR)"), "a statement va2cir.py has no rule for": ("V(ERR)  <+", "I(ERR)  <+")}
if __name__ == "__main__":
    if OUT.exists() and any(OUT.iterdir()): raise SystemExit("not empty: %s" % OUT)
    with cf.ThreadPoolExecutor(4) as X:
        so = X.submit(library, OUT / "library"); runs = {n: X.submit(discrete, n, *q) for n, q in {"96s": (T0, 96), "hour": (T0 // 3600 * 3600, 3600), "year": (1798761552, 96), "leap": (1835481552, 96)}.items()}; bad = {n: X.submit(discrete, "counter-%d" % i, T0, 96, sub(*q)) for i, (n, q) in enumerate(DIS.items())}
        L, why = None, ""
        if a.landed:
            f = Path(a.landed); L = f.read_text("utf-8") if f.is_file() else ""; why = "missing" if not f.is_file() else "empty"
            if L and not re.match(r"C  \d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ   CHNK\|", L.splitlines()[-1]): L, why = "", "not rows of the stream"
        if L: l0 = S.sec(L[3:23]) - 1; ln = S.sec(L.splitlines()[-1][3:23]) - l0; land = X.submit(discrete, "landed", l0, ln)
        runs = {n: r.result() for n, r in runs.items()}; bad = {n: r.result() for n, r in bad.items()}; so = so.result(); mix = X.submit(mixed, "mixed", so); cnt = {n: X.submit(mixed, "counter-mixed-%d" % i, so, sub(*q)) for i, (n, q) in enumerate(ANA.items())}; d, _, v = mix.result(); cnt = {n: r.result() for n, r in cnt.items()}
    for n, (t0, secs) in {"96s": (T0, 96), "hour": (T0 // 3600 * 3600, 3600), "year": (1798761552, 96), "leap": (1835481552, 96)}.items():
        for x, form, name in zip(runs[n], (S.STASH, S.OPEN), ("with the stash", "open line")):
            y = python(t0, secs, form); who = HIS if form == S.STASH else READ
            for k in ("md5", "sha256"): eq("discrete", "%s..%s" % (S.stamp(t0 + 1), S.stamp(t0 + secs)), name, "rows=%d" % x.count("\n"), "sha2" if k == "sha256" else k, h(x, k), h(y, k), who=who)
    if L:
        r = re.compile(r"\|ran=\S+$", re.M); x, y = r.sub("", land.result()[0]), r.sub("", cut(L)); who = re.search(r"\|ran=(\S+)$", L, re.M)[1]; age = int(time.time()) - l0 - ln; now = age <= FRESH
        which = ("%s..%s" % (S.stamp(l0 + 1), S.stamp(l0 + ln)), "rows=%d written in %s, the field ran= apart" % (x.count("\n"), who), "age=%ds, %s" % (age, "fresh" if now else "old: it does not count in the exit"))
        for k in ("md5", "sha256"):
            q = ("sha2" if k == "sha256" else k, h(x, k), h(y, k))
            if now: eq("landed", *which, *q, who=HIS)
            else: print("CHNK|wave-ams|" + "|".join(("landed",) + which) + "|%s|%s%s%s|%s|ran=%s" % (q[0], q[1], "==" if q[1] == q[2] else "!=", q[2], READ, os.environ["RAN"]), flush=True)
    elif a.landed: print("CHNK|wave-ams|landed|no bundle to read: %s|the comparison above is against stream.py alone|%s|ran=%s" % (why, UB, os.environ["RAN"]), flush=True)
    m = [(d / f).read_text("utf-8") for f in ("console.log", "console.live.log")]
    for x, y, name in zip(m, runs["96s"], ("with the stash", "open line")): eq("mixed", "steps from the crossings of the wave", name, "sha2", h(x, "sha256"), h(y, "sha256"), who=HIS if name[0] == "w" else READ)
    w = [l for l in (d / "lines.chnk").read_text("utf-8").splitlines() if "|lines|" in l][0]; say(w.endswith("exit=0"), "mixed", w.split("|", 2)[2].replace("|exit=0", ""))
    b, cy, cb, br = M.control([l for l in m[0].splitlines()]); say(not b and (cy, cb) == (16, 2), "mixed", "read by the monitor of the fires", "cycles=%d" % cy, "control bits=%d" % cb, "branch=%d" % br, who=HIS)
    for n, ok, x, who in judge(v): say(ok, "voltage", n, x, who=who)
    good = python(T0, 96, S.STASH)
    def counter(n, seen, own): global rc; rc = rc or (0 if seen else 1); print("CHNK|counter|%s|%s|exit=%d|ran=%s" % (n, own or "not seen", 125 if seen else 0, os.environ["RAN"]), flush=True)
    for n, (x, _) in bad.items(): q = x.count("|exit=125|"); j = M.control(x.splitlines()); counter(n, q and x != good, "%d rows of the model itself answer 125%s" % (q, "; the monitor: " + j[0][0] if j[0] else ""))
    for n, (dd, e, vv) in cnt.items():
        if e: counter(n, e == 125, "va2cir.py answers %d" % e); continue
        no = [q[0] for q in judge(vv) if not q[1]]; q = (dd / "console.log").read_text("utf-8").count("|exit=125|"); counter(n, no or q, "; ".join((["voltage: " + ", ".join(dict.fromkeys(no))] if no else []) + (["%d rows of the model answer 125" % q] if q else [])))
    print("CHNK|wave-ams|exit=%d|ran=%s" % (rc, os.environ["RAN"])); sys.exit(rc)
