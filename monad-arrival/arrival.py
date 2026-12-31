#!/usr/bin/env python3
"""arrival.py: the plumbing and the CFD ring, by monad-arrival.json. root=$elihu3tz | env=$els
Owner, 2026-12-31T01:33:32Z, with monad-arrival.json attached: "עדכן זרם plumbing וcfd בהתאם"
His ring: "הזרם נשאר 1mA"; "כל קשת ln2 היא מפורמט fet והיא מחברת בין שני mos אבל כל mos מחבר גם 2 קשתות".
  arrival.py read            the file: WAITING = monad.sm is still awaited there, so joined=0 and the ring is as the plumbing holds it.
                             Any other status has no definition yet: exit 2, and no mos is added.
  arrival.py join <out dir>  the ring of the fire that just ran (ring.els.out of plumbing/), handed to cad-els/ring_flow.py:
                             the CFD side takes its mos count from the plumbing and not from a number in a yml.
Exit 0: ==; 125: !=; 2: not defined or not reached. No fluid is solved here: the flow is the 1mA of the plumbing."""
import hashlib, json, math, os, re, subprocess, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent; TOP = HERE.parent
chnk = lambda *x: print("CHNK|" + "|".join(map(str, x)), flush=True)
eq = lambda x: "==" if x else "!="

def read():
    b = (HERE / "monad-arrival.json").read_bytes(); d = json.loads(b); st = d.get("status")
    chnk("arrival", "monad-arrival.json", "bytes=%d" % len(b), "sha256=" + hashlib.sha256(b).hexdigest(), "verbatim")
    chnk("arrival", "status=%s" % st, "checked_utc=%s" % d.get("checked_utc"), "writer=NOT(named in the file)")
    if st != "WAITING": chnk("arrival", "status=%s" % st, "NOT(defined)", "no mos added", "exit=2"); return None
    chnk("arrival", "joined=0", "monad.sm still awaited there"); return 0

def join(out):
    joined = read()
    if joined is None: return 2
    f = Path(out) / "ring.els.out"
    if not f.is_file(): chnk("plumbing", "ring.els.out", "NOT(reached)", "exit=2"); return 2
    v = {k.lower(): float(x) for k, x in re.findall(r"^\s*(v\w+)#branch\s*=\s*(\S+)", f.read_text(), re.M | re.I)}
    n = sum(k.startswith("vp") for k in v)
    arc = [v["vp%d" % k] + v["vq%d" % k] for k in range(n)]
    ok = n > 0 and len(v) == 2 * n + 1 and max(abs(i - 1e-3) for i in arc) < 1e-7
    chnk("plumbing", "ring of this fire", "mos=%d" % n, "joined=%d" % joined, "I=%.6f..%.6fmA" % (1e3 * min(arc), 1e3 * max(arc)), "1mA", eq(ok))
    p = subprocess.run([sys.executable, "-I", str(TOP / "cad-els" / "ring_flow.py")], env={**os.environ, "MOS": str(n)}, stdout=subprocess.PIPE, text=True)
    line = next((l for l in p.stdout.splitlines() if l.startswith("CHNK|flow|joined=%d|" % joined)), ""); print(line)
    same = p.returncode == 0 and "|mos=%d|arcs=%d|I=1.000000mA|==|" % (n + joined, n + joined) in line
    chnk("cfd", "ring_flow.py", "mos from the plumbing=%d" % n, "same ring", eq(same))
    P = dict(re.findall(r'"(\w+)"=\s*([\d.]+)mm', (TOP / "cad-els" / "torus.params").read_text("utf-8")))
    R, r = float(P["major"]), float(P["minor"]); area = math.pi * r * r
    chnk("cfd", "torus", "arc length=2*pi*R/%d=%.4fmm" % (n, 2 * math.pi * R / n), "J=I/A=%.4f A/m2" % (sum(arc) / n / (area * 1e-6)), "current density, not a fluid")
    chnk("cfd", "fluid solver", "NOT(executed)")
    rc = 0 if ok and same else 125
    chnk("arrival", "plumbing==cfd", "mos=%d" % n, "joined=%d" % joined, "exit=%d" % rc); return rc

if __name__ == "__main__":
    if sys.argv[1:] == ["read"]: sys.exit(2 if read() is None else 0)
    sys.exit(join(sys.argv[2]))
