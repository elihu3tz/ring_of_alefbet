"""idles_fire.py <console dir> <fire.mos.cells> <blobs dir>: the results of the idles, matched on the monitor of the fires.
Owner, 2026-12-29 01:07Z: "חבר את התוצאות למוניטור יריות ובדוק התאמה". Each run attempt is one fire (id = run id.attempt, as in plumbing/hour.py).
  1 the fires of the idles among themselves: every CHNK row but the clock rows, md5 and sha2
  2 the fires of the plumbing: their mos (fire.mos.cells) give the cycle md5 and sha2 that each fire logged; a mos is taken out for the fires before its "new" row
  3 every mos of the idles in every fire: the blob, then md5 and sha2 of the bytes in the idles' envelope, of the R runtime row and of the fire
Exit: 0 every pair equal, 125 otherwise."""
import hashlib, re, sys
from pathlib import Path
console, cells, blobs = map(Path, sys.argv[1:4])
RUN = "52391754012"; pairs = []
h = lambda b: (hashlib.md5(b).hexdigest(), hashlib.sha256(b).hexdigest())
say = lambda *a: print("CHNK|" + "|".join(map(str, a)), flush=True)
def eq(*a):
    *name, x, y = a; pairs.append((name, x, y)); say(*name, "%s%s%s" % (x, "==" if x == y else "!=", y))
def rows(d): return [(p.name[:-len(".chnk.log")], *l.split(" ", 1)) for p in sorted(d.glob("logs/*.chnk.log")) for l in p.read_text("utf-8").splitlines()]

idles = sorted(console.glob(RUN + ".*")); first = None; seen = {}
for d in idles:
    r = rows(d); m, s = h("\n".join(j + " " + t for j, _, t in r if not t.startswith("CHNK|clock|")).encode())
    say("fire", "idles", "id=" + d.name, "utc=" + min(u for _, u, _ in r)[:19] + "Z", "jobs=%d" % len({j for j, _, _ in r}), "rows=%d" % len(r))
    first = first or (d.name, m, s); eq("match", "idles", first[0], d.name, "md5", first[1], m); eq("match", "idles", first[0], d.name, "sha2", first[2], s)
    of = {}
    for j, _, t in r:
        q = re.match(r"CHNK\|hub\|mos\|([^|]+)\|sha1\|([0-9a-f]{40})==\2$", t)
        if q: of.setdefault(q[2], []).append(q[1])
    seen[d.name] = of
used = seen[idles[0].name]; eq("match", "idles", "mos of the fires", len({repr(v) for v in seen.values()}), 1)
rt = {q[1]: q.group(2, 3) for _, _, t in rows(idles[-1]) for q in [re.match(r"CHNK\|blob\|\d+\|sha1\|([0-9a-f]{8})==\1\|md5\|([0-9a-f]{8})==\2\|sha2\|([0-9a-f]{8})==\3$", t)] if q}

mos = [l.split("|") for l in cells.read_text("utf-8").splitlines() if not l.startswith("#")]
fires = []
for d in console.iterdir():
    if d.name.isdigit() and (d / "logs/hour.chnk.log").exists():
        t = [t for _, _, t in rows(d)]; q = [re.match(r"CHNK\|log\|([^|]+)\|", x) for x in t]; u = [x[1] for x in q if x]
        if u: fires.append((u[0], d.name, t))
fires.sort(); born = {}
for u, _, t in fires:
    for x in t:
        q = re.match(r"CHNK\|init\|new\|(.+)\|([0-9a-f]{12})$", x)
        if q: born.setdefault(q[2], u)
for u, name, t in fires:
    have = [r for r in mos if born.get(r[2][:12], "") <= u]; cm, cs = hashlib.md5(), hashlib.sha256()
    for r in reversed(have): cm.update(r[3].encode()); cs.update(r[4].encode())
    log = {q[1]: q[2] for x in t for q in [re.match(r"CHNK\|feedback\|cycle\|(md5|sha2)\|([0-9a-f]+)==", x)] if q}
    say("fire", "plumbing", "id=%s.1" % name, "utc=" + u, "mos=%d" % len(have))
    eq("match", "plumbing", name + ".1", "cycle", "md5", cm.hexdigest(), log.get("md5")); eq("match", "plumbing", name + ".1", "cycle", "sha2", cs.hexdigest(), log.get("sha2"))
    by = {r[2]: r for r in have}; eq("match", "idles in fire", name + ".1", "mos", sum(b in by for b in used), len(used))
by = {r[2]: r for r in mos}
for b, who in used.items():
    m, s = h((blobs / b).read_bytes()); r = by.get(b, ["", "", "none", "none", "none"])
    eq("mos", b[:8], "idles=%d" % len(who), "md5", m, r[3]); eq("mos", b[:8], "idles=%d" % len(who), "sha2", s, r[4])
    eq("mos", b[:8], "R", "md5,sha2", " ".join(rt.get(b[:8], ("none",))), m[:8] + " " + s[:8])
bad = [p for p in reversed(pairs) if p[1] != p[2]]
for n, x, y in bad: say("assert", *n, "exit=125")
say("assert", "end to start", "%d..1" % len(pairs), "==%d" % (len(pairs) - len(bad)), "!=%d" % len(bad), "exit=%d" % (125 if bad else 0))
sys.exit(125 if bad else 0)
