#!/usr/bin/env python3
"""hour.py: one hour of the plumbing. Time as in EXP710 (time.cells), then the switch by root, in the shape of the owner's NOT_Frame:
     activate = NAND(in window, hour open) = false  andalso  XOR(root = claude, root = elihu3tz) = true
     root = claude   -> the envelope ymlc.pack, closed: outer; then tpu: its mos mounted read-only, one core each, and closed again
     root = elihu3tz -> .els: init and inner
Verified as he defined (2026-12-26): input of the isolated run == output, in md5 and in sha2, read from the end to the start.
Env: STATE (log.csv), ENVELOPE; on .els also ELS, BARE, MOS_MOUNT, OUT, SRC, REPO_URL. Exit 0: activated or WAIT; 125: a != ."""
import csv, datetime as dt, hashlib, json, os, subprocess, sys
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import plumb
chnk = plumb.chnk
b = lambda x: "true" if x else "false"
def NAND(x, y): return not (x and y)
def XOR(x, y): return x != y
def parse(s): return dt.datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)

def roots(e=os.environ):
    """The root is read from the run itself: Claude's own container, or the owner's repository on GitHub in .els."""
    claude = e.get("CLAUDECODE") == "1"
    owner = e.get("GITHUB_ACTIONS") == "true" and e.get("GITHUB_REPOSITORY_OWNER") == "elihu3tz" and e.get("ACTIVE_ENV") == ".els"
    return claude, owner

def decide(now, cells, logged, claude, owner):
    start, end = parse(cells["from"]), None if cells["to"] == "open" else parse(cells["to"])
    slot = now.replace(minute=0, second=0, microsecond=0).strftime("%Y-%m-%dT%H")
    window = start <= now and (end is None or now < end); hour_open = slot not in logged
    n, x = NAND(window, hour_open), XOR(claude, owner)
    route = None if n or not x else "ymlc" if claude else ".els"
    cause = "" if route else "window" if not window else "hour already activated" if not hour_open else "two roots" if claude else "no root"
    return slot, window, hour_open, n, x, route, cause

def feedback(rows):
    """rows: (name, input md5, output md5, input sha256, output sha256). Asserted from the last to the first."""
    for name, m1, m2, s1, s2 in rows:
        if len(rows) < 4: chnk("feedback", name, "md5", m1 + ("==" if m1 == m2 else "!=") + m2); chnk("feedback", name, "sha2", s1 + ("==" if s1 == s2 else "!=") + s2)
    rc = 0; bad = 0
    for name, m1, m2, s1, s2 in reversed(rows):
        ok = m1 == m2 and s1 == s2
        if not ok: rc, bad = 125, bad + 1
        if len(rows) < 4 or not ok: chnk("assert", name, "exit=%d" % (0 if ok else 125))
    chnk("assert", "end to start", "%d..1" % len(rows), "md5+sha2", "==%d" % (len(rows) - bad), "!=%d" % bad, "exit=%d" % rc)
    return rc

def h(x): return hashlib.md5(x).hexdigest(), hashlib.sha256(x).hexdigest()

def envelope(man):
    pack = (Path(os.environ["ENVELOPE"]) / "ymlc.pack").read_bytes(); m, s = h(pack)
    rc = feedback([("ymlc.pack", man["pack_md5"], m, man["pack_sha256"], s)])
    n = len(man["mos"]); seen = sum((Path(os.environ.get("MOS_MOUNT", "/nonexistent")) / ("%03d.mos" % r["i"])).exists() for r in man["mos"])
    # Kirchhoff on the ring: one open fet in series opens it, so with no mos reachable no arc conducts
    mA = 1.0 if seen == n else 0.0
    chnk("cir", "agent", "fets_on=%d/%d" % (4 * seen, 4 * n), "between two mos", "I=%gmA" % mA, "0mA" + ("==" if mA == 0 else "!=") + "%gmA" % mA)
    done = [("outer", rc or (125 if mA else 0))]
    t = Path(os.environ["STATE"]) / "tpu" / "mount-tpu.sh"   # owner, 2026-12-26 15:24Z: add the mos-as-TPU mount to the hourly run
    if done[0][1] == 0: done.append(("tpu", tpu(t)))
    return done

def tpu(script):
    """Prints every line but the equal cores; all the cores are in tpu/mos-tpu.chnk."""
    p = subprocess.run(["bash", str(script)], stdout=subprocess.PIPE, text=True)
    for l in p.stdout.splitlines():
        if "|core=" not in l or "!=" in l: print(l, flush=True)
    chnk("mos-tpu", "exit=%d" % p.returncode); return p.returncode

def els(man_path):
    sh = lambda *a: subprocess.run(a).returncode
    act = str(HERE / "activate.sh"); e = os.environ; done = []
    rc = sh("bash", act, "bare") or sh(sys.executable, str(HERE / "plumb.py"), "init", *(["--own"] if e.get("OWN") == "1" else []), "--bare", e["BARE"], "--prev", e["PREV"], "--out", e["ENVELOPE"]) or sh("bash", act, "mount")
    if rc == 0:
        man = json.loads(man_path.read_text("utf-8")); mnt = Path(e["MOS_MOUNT"]); rows = []; cm, cs = hashlib.md5(), hashlib.sha256(); im, is_ = hashlib.md5(), hashlib.sha256()
        for r in man["mos"]:
            m, s = h((mnt / ("%03d.mos" % r["i"])).read_bytes()); rows.append((r["path"], r["md5"], m, r["sha256"], s))
        for _, a, x, c, y in reversed(rows): im.update(a.encode()); cm.update(x.encode()); is_.update(c.encode()); cs.update(y.encode())
        rc = feedback(rows); chnk("feedback", "cycle", "md5", im.hexdigest() + ("==" if im.digest() == cm.digest() else "!=") + cm.hexdigest()); chnk("feedback", "cycle", "sha2", is_.hexdigest() + ("==" if is_.digest() == cs.digest() else "!=") + cs.hexdigest())
    done.append(("init", rc))
    done.append(("inner", sh("bash", act, "inner") if rc == 0 else 125))
    if Path(e["MOS_MOUNT"]).is_dir(): sh("bash", act, "unmount")
    return done

def main():
    now = dt.datetime.now(dt.timezone.utc).replace(microsecond=0); utc = now.strftime("%Y-%m-%dT%H:%M:%SZ")
    cells = dict(l.split("=", 1) for l in (HERE / "time.cells").read_text("utf-8").splitlines() if "=" in l and not l.startswith("#"))
    log = Path(os.environ["STATE"]) / "log.csv"; log.parent.mkdir(parents=True, exist_ok=True)
    claude, owner = roots(); name = "claude" if claude else "elihu3tz"
    logged = {r["utc"][:13] for r in csv.DictReader(log.open(encoding="utf-8")) if r["event"].startswith("activation root=" + name)} if log.exists() else set()
    slot, window, hour_open, n, x, route, cause = decide(now, cells, logged, claude, owner)
    chnk("time", "utc=" + utc, "NAND(window=%s,hour_open=%s)=%s" % (b(window), b(hour_open), b(n)))
    chnk("root", "XOR(claude=%s,elihu3tz=%s)=%s" % (b(claude), b(owner), b(x)))
    if route is None: chnk("switch", "WAIT", cause); return 0
    chnk("switch", "root=" + name, "surface" if route == ".els" else "dive", route)
    man_path = Path(os.environ["ENVELOPE"]) / "manifest.json"
    done = envelope(json.loads(man_path.read_text("utf-8"))) if route == "ymlc" else els(man_path)
    first = not log.exists()
    with log.open("a", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        if first: w.writerow(["utc", "idle", "event", "status", "cause"])
        got = dict(done)
        for i in cells["idles"].split("|"):
            w.writerow([utc, i, "activation root=%s %s" % (name, route), "exit=%d" % got[i] if i in got else "WAIT", "" if i in got else "outer" if i == "tpu" and "outer" in got else "other root"])
    rc = next((r for _, r in done if r), 0); chnk("log", utc, *["%s=exit=%d" % d for d in done]); return rc

if __name__ == "__main__": sys.exit(main())
