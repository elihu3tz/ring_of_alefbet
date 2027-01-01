#!/usr/bin/env python3
"""wave_fire.py <url> <out dir> [--against <dir of a shooter>] [--last N]: the stash of the wave on the monitor of the fires, in the rows of idles_fire.py.
  1 each fire: its content against the sha2 in its own line, and against the rows that its UTC seconds give; how many seconds were written inside their own second
  2 the clock: every tick starts one second after the one before; a gap answers exit=125
  3 the control bits, read from the content: every eighth cycle of 2*pi, the XOR of the seven before it; the shots at 1/6, 1/3 and 2/3; the branch of log, one on at every boundary: no cycle missing, none twice
  4 both reflogs, rebuilt here from the clock alone, against the shooter's own files (--against)
  5 the console.log of all bundles through telemetry/log2console.py: rows, OTLP logs and traces
Exit: 0 every pair equal, 125 otherwise."""
import argparse, hashlib, json, os, re, subprocess, sys, tempfile
from fractions import Fraction as F
from pathlib import Path
sys.dont_write_bytecode = True; here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here); import stream as S
pairs = []; say = lambda *a: print("CHNK|" + "|".join(map(str, a)), flush=True)
def eq(*a): *n, x, y = a; pairs.append((n, x, y)); say(*n, "%s%s%s" % (x, "==" if x == y else "!=", y))
def want(a, b): return "".join(S.label(l, S.STASH) for s in range(a, b + 1) for l in S.rows(s, S.WANT if s % S.BUNDLE == 0 else None))
ROW = re.compile(r"^C  (\S+Z)   CHNK\|(shot|boundary|control|s)\|(.*?)\|root=")
def control(lines, last=None):
    """the cycles of these rows, read from the rows alone: what is wrong, how many cycles and control bits they close, and the branch reached."""
    bad, cyc, ctl, got, vals = [], 0, 0, {}, []
    for l in lines:
        q = ROW.match(l)
        if not q: continue
        t, kind, f = S.sec(q[1]), q[2], S.fields(q[3]); n, k = S.where(t)
        if kind == "shot":
            if f["cycle"] != str(n) or S.AT.get(k) != f["at"]: bad.append("shot %s of cycle %s at %s" % (f["at"], f["cycle"], q[1]))
            got[f["at"]] = f["shot"]
        elif kind == "s":
            if k == S.CYCLE:
                N = int(f["branch"])
                if last is not None and N != last + 1: bad.append("branch %d after %d" % (N, last))
                if N * S.CYCLE != t: bad.append("branch %d away from %s" % (N, q[1]))
                last = N; cyc += 1
        elif kind == "boundary":
            b = "".join(got.get(S.AT[p], "-") for p in S.PLACES); v = sum(int(x) << i for i, x in enumerate(b) if x != "-"); vals.append(v)
            if b != f["shots"] or v != int(f["value"]) or k != S.CYCLE: bad.append("cycle %s: %s read, %s written" % (f["cycle"], b, f["shots"]))
            got = {}
        else:
            ctl += 1; v = vals[-S.CTL:]
            if t % S.BUNDLE or (len(v) == S.CTL and (S.xor(v[:-1]) != v[-1] or sorted(v) != list(range(S.CTL)))): bad.append("control bit at %s over %s" % (q[1], v))
    return bad, cyc, ctl, last
h = lambda t, k="sha256": hashlib.new(k, t.encode()).hexdigest()
if __name__ == "__main__":
    os.environ["TZ"] = "UTC"; p = argparse.ArgumentParser(); p.add_argument("url"); p.add_argument("out"); p.add_argument("--against"); p.add_argument("--last", type=int, default=60); a = p.parse_args(); out = Path(a.out); (out / "logs").mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as d:
        E = S.Envelope(d, a.url); tip = E.tip(a.last + 12); t = E.ticks(tip, a.last); E.restash(t); end = last = None; allrows = []; total = 0
        for c, w, f in t:
            x = E.out("show", w + ":console.log") + "\n"; b = S.sec(f["from"]); say("fire", "wave", "id=" + f["id"], "utc=" + f["from"], "rows=" + f["rows"], "late=" + f["late"], "on=" + E.out("rev-parse", "--short", w + "^1", ok=False))
            eq("match", "wave", f["from"], "sha2 of its line", h(x)[:16], f["sha2"]); eq("match", "wave", f["from"], "md5 of its seconds", h(x, "md5"), h(want(b, S.sec(f["to"])), "md5")); eq("match", "wave", f["from"], "tick and stash", E.out("rev-parse", c + "^{tree}"), E.out("rev-parse", w + "^{tree}"))
            if end is not None: eq("match", "clock", f["from"], "seconds left out", b - end - 1, 0)
            bad, n, c8, last = control(x.splitlines(), last); eq("match", "control", f["from"], "wrong", "; ".join(bad) or 0, 0); end = S.sec(f["to"]); q = end - b + 1; allrows += x.splitlines(); total += q
            eq("match", "control", f["from"], "cycles, control bits", "%d,%d" % (n, c8), "%d,%d" % (end // S.CYCLE - (b - 1) // S.CYCLE, end // S.BUNDLE - (b - 1) // S.BUNDLE)); eq("match", "written in time", f["from"], *f["on time"].split("/"))
        if a.against:
            for n, ref in (("stash", "refs/stash"), ("HEAD", "HEAD")):
                rd = lambda r: [l.split(" ", 1)[1] for l in (Path(r) / ".envelope/logs" / ref).read_text("utf-8").splitlines() if "CHNK|fire|" in l]; mine, its = rd(d), rd(a.against); i = next((i for i, l in enumerate(mine) if its and l.split(" ")[0] == its[-1].split(" ")[0]), -1); mine = mine[:i + 1]; its = its[-len(mine):] if mine else its   # up to the last entry the shooter itself saw
                eq("match", "reflog " + n, "rebuilt from the clock, the shooter's own", "lines", len(mine), len(its)); eq("match", "reflog " + n, "rebuilt from the clock, the shooter's own", "sha2", h("\n".join(mine)), h("\n".join(its)))
    (out / "logs/wave.chnk.log").write_text("".join(re.sub(r"^C  (\S+)Z   ", r"\1.0000000Z ", l) + "\n" for l in allrows), encoding="utf-8")
    subprocess.run([sys.executable, "-I", here + "/log2console.py", "wave", str(out / "logs"), str(out)], check=True, stdout=subprocess.DEVNULL)
    con = [l.split("  ", 1)[1] for l in (out / "console.log").read_text("utf-8").splitlines() if l.startswith("wave  ")]; eq("match", "monitor", "console.log, the stash, %d seconds" % total, "sha2", h("\n".join(con)), h("\n".join(l.split("  ", 1)[1] for l in allrows)))
    eq("match", "monitor", "otlp-logs.json", "records", len(json.loads((out / "otlp-logs.json").read_text("utf-8"))["resourceLogs"][0]["scopeLogs"][0]["logRecords"]), len(allrows))
    bad = [q for q in reversed(pairs) if q[1] != q[2]]
    for n, x, y in bad: say("assert", *n, "exit=125")
    say("assert", "end to start", "%d..1" % len(pairs), "==%d" % (len(pairs) - len(bad)), "!=%d" % len(bad), "exit=%d" % (125 if bad else 0)); sys.exit(125 if bad else 0)
