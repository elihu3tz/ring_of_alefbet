#!/usr/bin/env python3
"""engine.py <torus.params> <out dir> [<dir of the exports kept in the namespace, with their torus.params>]: an open CAD engine in place of SolidWorks, which is not on ubuntu.
Owner, 2026-12-31T01:04:27Z: "נסה לחבר למנוע סולידוורקס"; 01:11:27Z: "מנוע פתוח על $els".
Engine: build123d on Open CASCADE (nanocct), no display. It writes torus.step (AP214, mm) and torus.stl (binary, mm), reads both back and compares.
Shape: the torus is the owner's, 2026-12-30T22:51:16Z: "אני גם מוסיף לפואנקרה טורוס" (poincare-torus/check.py: a solid torus on each side of circle x circle).
Sizes: the namespace holds none for it. major, minor and deviation in torus.params are the agent's, in the "name"= value lines of a SolidWorks equations file.
major = center of the ring to center of the tube, minor = radius of the tube, deviation = how far an STL triangle may be from the surface.
exit 0 every pair is ==, 125 one is !=, 2 the parameters are not readable."""
import hashlib, math, re, struct, sys
from collections import Counter
from importlib.metadata import version
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8"); rc = 0
def say(*a): print("CHNK|cad|" + "|".join(map(str, a)), flush=True)
def eq(what, got, want, tol=None):
    global rc; ok = got == want if tol is None else abs(got - want) <= tol; rc = rc if ok else 125
    s = (lambda x: "%.6f" % x) if isinstance(want, float) else str
    say(what, s(got) + ("==" if ok else "!=") + s(want), *([] if tol is None else ["within %.3g" % tol]))
def digest(b): return hashlib.md5(b).hexdigest(), hashlib.sha256(b).hexdigest()
src, out = Path(sys.argv[1]), Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True)
P = {m[1]: float(m[2]) for m in re.finditer(r'^\s*"([^"]+)"\s*=\s*([0-9.]+)\s*mm\s*$', src.read_text("utf-8-sig"), re.M)}
R, r, dev = (P.get(k, 0.0) for k in ("major", "minor", "deviation"))
if not 0 < r < R or not 0 < dev < r: say("params", P, "0<minor<major and 0<deviation<minor", "exit=2"); sys.exit(2)
say("params", "major=%gmm" % R, "minor=%gmm" % r, "deviation=%gmm" % dev)
from build123d import Solid, export_step, export_stl, import_step
say("engine", "build123d=" + version("build123d"), "nanocct=" + version("nanocct"), "Open CASCADE", "display=none")
V, A = 2 * math.pi**2 * R * r * r, 4 * math.pi**2 * R * r; box = (2 * (R + r), 2 * (R + r), 2 * r)
def solid(name, s):
    eq(name + "|solids", len(s.solids()), 1); eq(name + "|valid", s.is_valid if isinstance(s.is_valid, bool) else s.is_valid(), True)
    eq(name + "|volume mm3", s.volume, V, 1e-9 * V); eq(name + "|area mm2", s.area, A, 1e-9 * A); b = s.bounding_box()
    for n, lo, hi, w in zip("xyz", b.min, b.max, box): eq(name + "|box " + n, hi - lo, w, 1e-5); eq(name + "|box center " + n, (hi + lo) / 2, 0.0, 1e-5)
torus = Solid.make_torus(R, r); torus.label = "torus"; solid("built", torus)
step, stl = out / "torus.step", out / "torus.stl"
export_step(torus, step, timestamp="2026-12-31T01:11:27")   # a fixed time: the same parameters give the same bytes
# the mesher goes by the angle here and not by the length it is given, and it takes about half of that angle; so the angle comes from the deviation, and the result is measured below
export_stl(torus, stl, tolerance=dev, angular_tolerance=3.6 * math.acos(1 - dev / (R + 2 * r)))
t = re.sub(r"\s+", "", step.read_text("utf-8"))
eq("step|schema AP214", "FILE_SCHEMA(('AUTOMOTIVE_DESIGN" in t, True); eq("step|unit mm", "SI_UNIT(.MILLI.,.METRE.)" in t, True); eq("step|a torus, not triangles", t.count("TOROIDAL_SURFACE("), 1)
solid("step read back", import_step(step))
b = stl.read_bytes(); n = struct.unpack_from("<I", b, 80)[0]; eq("stl|bytes", len(b), 84 + 50 * n)
T = [tuple(tuple(x + 0.0 for x in f[i:i + 3]) for i in (3, 6, 9)) for f in struct.iter_unpack("<12fH", b[84:])]
E = Counter((q[i], q[(i + 1) % 3]) for q in T for i in range(3)); X = {v for q in T for v in q}
eq("stl|triangles with an edge of no length", sum(len(set(q)) < 3 for q in T), 0)
eq("stl|closed: every edge once in each direction", sum(c != 1 or E.get((y, x)) != 1 for (x, y), c in E.items()), 0)
eq("stl|euler, as the surface in poincare-torus/check.py", len(X) - len(E) // 2 + len(T), 0)
vol = sum(a[0] * (p[1] * q[2] - p[2] * q[1]) - a[1] * (p[0] * q[2] - p[2] * q[0]) + a[2] * (p[0] * q[1] - p[1] * q[0]) for a, p, q in T) / 6
eq("stl|volume mm3, triangles against the solid", vol, V, A * dev)
off = lambda x, y, z: abs(math.hypot(math.hypot(x, y) - R, z) - r); mean = lambda *v: [sum(c) / len(v) for c in zip(*v)]
eq("stl|farthest corner from the surface mm", max(off(*v) for v in X), 0.0, 4e-7 * (R + r))   # an STL holds 32-bit numbers
eq("stl|farthest middle of an edge or a triangle mm", max(off(*m) for a, p, q in T for m in (mean(a, p), mean(p, q), mean(q, a), mean(a, p, q))), 0.0, dev)
for i, c in enumerate("xyz"): eq("stl|box " + c, max(v[i] for v in X) - min(v[i] for v in X), box[i], 2 * dev)
say("stl", "triangles=%d" % len(T), "volume off by %.3f%%" % (100 * (vol / V - 1)))
kept = Path(sys.argv[3]) if len(sys.argv) > 3 else None
if kept and (kept / "torus.params").read_bytes() != src.read_bytes(): say("feedback", "the kept exports are of other parameters", "NOT(compared)"); kept = None
for f in (step, stl):
    d = digest(f.read_bytes()); say("export", f.name, "bytes=%d" % f.stat().st_size, "md5=" + d[0], "sha256=" + d[1])
    if kept:
        for a, x, y in zip(("md5", "sha256"), d, digest((kept / f.name).read_bytes())): eq("feedback|%s|%s" % (f.name, a), x, y)
say("SolidWorks", "opening the files in it", "NOT(executed)"); say("exit=%d" % rc); sys.exit(rc)
