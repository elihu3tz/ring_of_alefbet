#!/usr/bin/env python3
"""flip.py: ymlc.pack stays static, every shot leaves a new zlib beside it, and the shot is a flip. Owner, 2026-12-29 03:44Z:
"ymlc יכולה להשאר סטטית, מה שישתנה זה הzlib שהhanshake יוצרים, ואולי היריה זה היפוך gitignore githistory או mos fet"
zlib      order/pack.py as it is (level 0, base 85, root=$elihu3tz, env=$els). Its words: the envelope, the zlib before, the fire, its place in UTC, the side after the flip.
ignore    way A: one entry, the static envelope, is in gitignore or in githistory. plan/commute.py: "One exchange of the two fields is a NOT: H(x) = NOT I(x)", "one exchange flips, two return". I(x) and H(x) are read from git (check-ignore, ls-files), not from our own words.
mosfet    way B: [source] and [drain] of the contract mosfet.toml change places, and delta = drain - source changes its sign.
Which fire shoots is our reading: one that answered exit=0. The place is the control bit of UTC, ceil(t/48).
The label is the owner's, 03:42Z: "אולי זה הרגע בו הסביבה ubuntu והשורש $elihu3tz ושאר הזמן הסביבה בגבול $els": a shot on a meeting of the 24 and the 25 side (an even second of UTC: 1/3, 2/3, the control bit) is env=ubuntu, else env=$els.
The split into seconds is our reading, so it is co-authored. It stands in the new zlib only; pack.py's own header keeps env=$els, and no label that is already written changes.
  flip.py els <state dir> <run id.attempt> [points.json]      the fire of plumbing-hourly.yml, read from GitHub: both ways and, beside them, dual.py
  flip.py fire <ignore|mosfet> <state dir> <fire.json> | flip.py check <ignore|mosfet> <state dir>      exit 0, or 125: the envelope changed, a flip that is only half, a zlib that is missing or changed, a place that goes back."""
import hashlib as H, importlib.util, json, os, re, subprocess, sys, tempfile, time, tomllib
from pathlib import Path
sys.dont_write_bytecode = True; os.environ["TZ"] = "UTC"; time.tzset(); here = Path(__file__).resolve().parent
def load(n, *P):
    for p in P:
        if p.is_file(): s = importlib.util.spec_from_file_location(n, p); m = importlib.util.module_from_spec(s); s.loader.exec_module(m); return m
    raise SystemExit("CHNK|flip|%s is not here|exit=125" % n)
PK = load("pack", here.parent / "order" / "pack.py"); sec = lambda t: int(time.mktime(time.strptime(t, "%Y-%m-%dT%H:%M:%SZ"))); place = lambda t: -(-t // 48); value = lambda t: ((t - 1) // 6 + 1) % 8
ENV = next((p for p in (here / "static" / "ymlc.pack", here.parent / "stream" / "doc" / "ymlc.pack") if p.is_file()), here / "ymlc.pack")
SUM = "b2ea0295399dd84888abbab3d899a910c374d1ff f4449a80cfd6e03c19c986e8f26fe5881b6b3e910431f5c86af3154520bfa78d"   # sha1 and sha2 of ymlc.pack, as 123eda2e holds it
LINK = "123eda2e0540bf4f3899b6096bafcd5cff9b340c"; sha2 = lambda b: H.sha256(b).hexdigest(); sha1 = lambda b: H.sha1(b).hexdigest()
class Stop(Exception): pass
def start(way):
    if way == "ignore": return {"gitignore": b"# gitignore of the shots. Pair: githistory (one crossing each).\n", "githistory": b"# githistory of the shots. Pair: gitignore (one crossing each).\n/ymlc.pack\n"}
    return {"mosfet.toml": (here / "mosfet.toml").read_bytes()}
def flip(way, F):
    """the shot. Bytes in, bytes out: twice gives the same bytes."""
    if way == "ignore":
        h = {k: b.split(b"\n", 1) for k, b in F.items()}; return {"gitignore": h["gitignore"][0] + b"\n" + h["githistory"][1], "githistory": h["githistory"][0] + b"\n" + h["gitignore"][1]}
    m = re.fullmatch(rb"(.*?\[source\]\n)(.*?)(\n\[drain\]\n)(.*?)(\n\[gate\]\n.*)", F["mosfet.toml"], re.S)
    if not m: raise Stop("the contract has no source and drain")
    a, s, b, d, z = m.groups(); return {"mosfet.toml": a + d + b + s + z}
def side(way, F, n=0):
    """on which side the entry is, exactly one; both or neither is half a flip."""
    if way == "ignore":
        with tempfile.TemporaryDirectory() as t:
            g = lambda *a, **k: subprocess.run(["git", "-C", t, *a], capture_output=True, env={**os.environ, "GIT_CONFIG_GLOBAL": "/dev/null"}, **k); g("init", "-q"); (Path(t) / ".gitignore").write_bytes(F["gitignore"]); b = g("hash-object", "-w", str(ENV)).stdout.decode().strip()
            for l in F["githistory"].decode().splitlines():
                if l.startswith("/"): g("update-index", "--add", "--cacheinfo", "100644," + b + "," + l[1:])
            I = int(g("check-ignore", "-q", "--no-index", "ymlc.pack").returncode == 0); H_ = int(g("ls-files", "ymlc.pack").stdout == b"ymlc.pack\n")
        if I ^ H_ != 1: raise Stop("half a flip: I=%d H=%d, the entry is on %s" % (I, H_, "both sides" if I else "neither side"))
        return "gitignore" if I else "githistory", "I=%d H=%d XOR=1" % (I, H_)
    c = tomllib.loads(F["mosfet.toml"].decode()); E = [c["source"]["runtime"], c["drain"]["runtime"]]; w = tomllib.loads((here / "mosfet.toml").read_text("utf-8")); W = [w["source"]["runtime"], w["drain"]["runtime"]]
    if sorted(E) != sorted(W): raise Stop("half a flip: source=%s drain=%s" % tuple(x.split("/")[-1] for x in E))
    f = E == W; return "shot->envelope" if f else "envelope->shot", "delta=%+d" % (-n if f else n)
def words(b): return dict(l.split("=", 1) for l in b.decode().splitlines() if "=" in l)
def envelope():
    b = ENV.read_bytes(); want = SUM.split()
    if [sha1(b), sha2(b)] != want: raise Stop("the envelope changed: sha2 %s!=%s" % (sha2(b)[:12], want[1][:12]))
    return sha2(b)
def chain(way, state):
    """every zlib in order: (name, bytes, words). Stops where one is changed or missing."""
    out, prev = [], LINK
    for i, p in enumerate(sorted(Path(state).glob("shot-*.zlib.b85"))):
        b = p.read_bytes(); r = PK.unpack(b)
        if not r: raise Stop("%s changed" % p.name)
        w = words(r[1])
        if w["before"] != prev: raise Stop("a zlib is missing before %s, its sha2 is %s" % (p.name, w["before"][:16]))
        out.append((p.name, b, w)); prev = sha2(b)
    return out, prev
def fire(way, state, F):
    S = Path(state); S.mkdir(parents=True, exist_ok=True); e = envelope(); t = sec(F["utc"]); say = lambda *n: print("CHNK|flip|%s|fire=%s|place=%d|day=%d/1800|value=%d|" % (way, F["id"], place(t), (place(t) - 1) % 1800 + 1, value(t)) + "|".join(map(str, n)))
    C, prev = chain(way, S); T = start(way); m = int(C[-1][2]["shot"]) if C else 0
    for _ in range(m): T = flip(way, T)
    held = {k: (S / k).read_bytes() for k in T if (S / k).is_file()} or T; side(way, held); at = side(way, T); rc, lost = 0, []
    seen = {w["fire"] for _, _, w in C} | {x.split("@")[0] for _, _, w in C for x in w.get("lost", "").split(",")}; last = int(C[-1][2]["place"]) if C else 0
    if F["id"] in seen: say("this fire is here already", "exit=0"); return 0
    if place(t) < last: raise Stop("the place goes back, %d after %d" % (place(t), last))
    if F["exit"] != 0: say("the hour answered exit=%s, no shot" % F["exit"], "side=" + at[0], "exit=0"); return 0
    # a fire that GitHub lists and no zlib holds: its place from UTC, its name and its exit from GitHub, its sha2 is U
    for i, u, x in F.get("known", []):
        if i not in seen and i != F["id"] and x == 0 and last <= place(sec(u)) <= place(t) and sec(u) <= t: lost.append("%s@%d" % (i, place(sec(u)))); T = flip(way, T)
    if held != T and not lost: raise Stop("the files are not where the last zlib left them, and no lost fire is known")
    lines = ["%s=%s" % (k, F[k]) for k in ("by", "utc", "exit", "head", "points")]; T = flip(way, T); now, how = side(way, T, len(lines)); n = m + len(lost) + 1
    s = "\n".join(["envelope=" + e, "before=" + prev, "shot=%d" % n, "fire=" + F["id"], "place=%d" % place(t), "value=%d" % value(t), "side=" + now, "step=%d/6" % ((t - 1) % 6 + 1), "moment=" + ("meeting" if t % 2 == 0 else "boundary"), "root=$elihu3tz", "env=" + ("ubuntu" if t % 2 == 0 else "$els"), "split=co-authored"] + lines + (["lost=" + ",".join(lost), "lost_sha2=U"] if lost else [])) + "\n"; b = PK.pack("shot-%05d" % n, s.encode(), 0); (S / ("shot-%05d.zlib.b85" % n)).write_bytes(b)
    for k, x in T.items(): (S / k).write_bytes(x)
    rc = 125 if lost else 0; say("shot=%d" % n, "flip %s->%s" % (at[0], now), how, "zlib=%s" % sha2(b)[:12], *(["lost=" + ",".join(lost), "their sha2=U"] if lost else []), "exit=%d" % rc); return rc
REPO = os.environ.get("GITHUB_REPOSITORY", "elihu3tz/ring_of_alefbet"); HOUR = ".github/workflows/plumbing-hourly.yml"
def gh(p):
    r = subprocess.run(["gh", "api", "repos/%s/actions/%s" % (REPO, p)], capture_output=True)
    return json.loads(r.stdout) if r.returncode == 0 else None
def run_of(id):
    """one fire as GitHub holds it: (fire, whether it had the job flip). None when there is no such fire."""
    m = re.fullmatch(r"(\d+)\.(\d+)", id or ""); r = m and gh("runs/%s/attempts/%s" % m.groups()); j = r and gh("runs/%s/attempts/%s/jobs" % m.groups())
    if not j or r["path"].split("@")[0] != HOUR: return None
    J = {x["name"]: x for x in j["jobs"]}; h = J.get("hour")
    if not h or h["status"] != "completed": return None
    return dict(id=id, by=r["event"], utc=h["completed_at"], exit=0 if h["conclusion"] == "success" else 125, head=r["head_sha"]), "flip" in J
def els(state, id, points=None):
    got = run_of(id)
    if not got: raise Stop("fire %s is not on GitHub, or its hour has not answered" % id)
    F = got[0]; p = Path(points) if points else None; F["points"] = "sha2:" + sha2(p.read_bytes())[:16] if p and p.is_file() else "U"; C, _ = chain("ignore", Path(state) / "ignore")
    since = C[-1][2]["utc"] if C else None; seen = {w["fire"] for _, _, w in C}; K = []; page = 1
    while page <= 10:
        R = gh("workflows/plumbing-hourly.yml/runs?per_page=100&page=%d&branch=%%40elihu3tz%s" % (page, "&created=%%3E%s" % time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(sec(since) - 9000)) if since else ""))
        if R is None: raise Stop("the list of fires was not read")
        for r in R["workflow_runs"]:
            for a in range(1, r["run_attempt"] + 1):
                i = "%d.%d" % (r["id"], a)
                if i != id and i not in seen and r["created_at"] < F["utc"]:
                    q = run_of(i)
                    if q and q[1]: K.append((i, q[0]["utc"], q[0]["exit"]))
        if len(R["workflow_runs"]) < 100 or not since: break
        page += 1
    F["known"] = sorted(K, key=lambda x: x[1]); rc = 0
    for w in ("ignore", "mosfet"):
        for go in (lambda: fire(w, Path(state) / w, F), lambda: check(w, Path(state) / w) if list((Path(state) / w).glob("*.b85")) else 0):
            try: rc = go() or rc
            except (Stop, KeyError, ValueError, OSError) as x: print("CHNK|flip|%s|%s|exit=125" % (w, str(x)[:200])); rc = 125
    return rc
def check(way, state):
    e = envelope(); C, _ = chain(way, state); T = start(way); bad = []; k = 0
    for name, b, w in C:
        while k < int(w["shot"]): T = flip(way, T); k += 1
        if side(way, T)[0] != w["side"]: bad.append("%s side" % name)
        if w["envelope"] != e: bad.append("%s envelope" % name)
        if int(w["place"]) != place(sec(w["utc"])) or int(w["value"]) != value(sec(w["utc"])): bad.append("%s place" % name)
    if any((Path(state) / x).read_bytes() != b for x, b in T.items()): bad.append("the files differ from the flips")
    if flip(way, flip(way, T)) != T or flip(way, T) == T: bad.append("two flips do not return")
    print("CHNK|flip|%s|check|shots=%d|zlib=%d|bytes=%d|envelope=%s static|two flips == same bytes|%s|exit=%d" % (way, k, len(C), sum(len(b) for _, b, _ in C), e[:12], "; ".join(bad) or "all ==", 125 if bad else 0)); return 125 if bad else 0
if __name__ == "__main__":
    a = sys.argv[1:]
    try:
        if a[:1] == ["fire"] and len(a) == 4 and a[1] in ("ignore", "mosfet"): sys.exit(fire(a[1], a[2], json.loads(Path(a[3]).read_text("utf-8"))))
        if a[:1] == ["els"] and len(a) in (3, 4): sys.exit(els(*a[1:]))
        if a[:1] == ["check"] and len(a) == 3 and a[1] in ("ignore", "mosfet"): sys.exit(check(a[1], a[2]))
    except (Stop, KeyError, ValueError, OSError) as x: print("CHNK|flip|%s|exit=125" % str(x)[:220]); sys.exit(125)
    sys.exit(__doc__)
