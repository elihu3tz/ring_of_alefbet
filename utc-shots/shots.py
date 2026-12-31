#!/usr/bin/env python3
"""shots.py: the shot of the plumbing, fired by UTC at its discrete seconds, without a stop. root=$elihu3tz|env=$els. Owner, 2026-12-31:
  00:42:20Z "נסה לחווט לשעון utc בשניות הבדידות כטריגר המפעיל גל לוגיסטי ואז לא צריך להשאיר פתוח"; 00:45:15Z his two snippets (audit.py, abba.py), "נסה לחווט לשעון ולבדוק אם משפר"; 00:47:32Z "החל מעכשיו רציף"
From the namespace: @(timer(0, TICK)) of node-adapter/clk/kernel8_clock.vams = the discrete second; @(cross(...)) of verilog-ams/wave.vams = the moment read from the wave; C(theta) and VA+VB=VDD of stream/transcend.py and wave.vams.
Our reading (co-authored): one cycle of 2*pi is one bundle of the console.log, 48 s, counted from 1970, so 75 cycles an hour. Every discrete second triggers one value of the wave, VA=C(theta), VB=C(theta+pi).
  The shot falls where the wave comes down through VA == VB, theta=3*pi/2, 75% of the circle ("בכל סגירה של 75% מעגל", 2026-12-29), and that is exactly a whole second: the 36th of the 48.
  The wave has no memory: any machine at the same second has the same value, so nothing has to stay open, neither a task nor a session.
One shot = the checks of the envelope (plumbing/hour.py envelope: ymlc.pack in md5 and sha2, 0mA while it is closed, its mos mounted read-only as cores of the ring) + one line CHNK|RUN|...|YMLC_SHA256= in the form audit.py reads.
Between shots the branches are looked at once; when one moved, init greps again, so the envelope of the next shot is the one of that moment. foldo1 is never fetched, listed or read.
A slot of the clock is 4 hours, [a,b). The job of a slot starts before it and waits for its first second; the one before goes on until the next one shoots.
  shots.py <state dir> --id ID [--event NAME] [--others CMD] [--prev CMD] [--hard MIN] [--cycles N]
    --others prints one line a shooting run: id, created_at, event. --prev brings the state of the last finished job into $PREV_DIR.
Env: REPO_URL; HEAD_BRANCH (default @elihu3tz). Exit: 0, 125 when a check differs or a shot is missing."""
import argparse, contextlib, csv, hashlib, io, json, os, queue, re, shutil, signal, subprocess, sys, threading, time
from pathlib import Path
sys.dont_write_bytecode = True; HERE = Path(__file__).resolve().parent; ROOT = HERE.parent; PLUMB = ROOT / "plumbing"; sys.path[:0] = [str(PLUMB), str(ROOT / "stream")]
import transcend as T, hour, points
sys.path.append(str(HERE)); import helpers   # owner, 2026-12-31T01:16:10Z: "חבר גם את ההלפרים למערכת"
S, TURN, SLOT, EARLY, KEEP = 10**9, 48, 14400, 3600, 5000; LABEL = "root=$elihu3tz|env=$els"
stamp = lambda s: time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(s))
def sec(t): return int(time.mktime(time.strptime(t, "%Y-%m-%dT%H:%M:%SZ"))) - time.timezone
def slot(created, event):
    """the seconds a run owns: the slot it was started in, and for the clock's own start the slot that begins within the hour."""
    b = created // SLOT * SLOT + SLOT
    return (b, b + SLOT) if event == "schedule" and b - created <= EARLY else (created, b)
def wave(s):
    th = T.ang(s % TURN, TURN // 2); return th, T.num(T.C(th)), T.num(T.C(th + "+pi"))
class Trigger:
    """fed one discrete second after the other; answers True on the second where VA comes down to VB or through it."""
    def __init__(self): self.d = None; self.at = None; self.ok = True
    def __call__(self, s):
        self.ok = self.ok and (self.at is None or s == self.at + 1); self.at = s; self.th, a, b = wave(s); self.ok = self.ok and bool(abs(a + b - 1) < T.TOL)
        d, last, self.d = a - b, self.d, a - b; self.meet = bool(abs(d) < T.TOL); return last is not None and last > T.TOL and d < T.TOL
class Shots:
    def __init__(self, a):
        self.a, self.d, self.rc, self.q = a, Path(a.dir).resolve(), 0, queue.Queue(); self.stop = threading.Event(); self.wake = threading.Event(); self.runs = Path(os.environ.get("RUNNER_TEMP", "/tmp")) / "els/runs/runs.chnk"
        for p in (self.d / "tpu", self.runs.parent): p.mkdir(parents=True, exist_ok=True)
        for f in ("mount-tpu.sh", "mos_tpu.py"): shutil.copy(HERE / "tpu" / f, self.d / "tpu" / f)
        self.bare, self.seen, self.ready, self.gen = self.d / "bare.git", None, None, 0; self.n = self.fired = self.gaps = 0; self.n = None; self.first = None; self.sum = ""; self.before = None; self.merged = not a.prev
        os.environ.update(STATE=str(self.d), REPO_URL=os.environ.get("REPO_URL", ""), BARE=str(self.bare), ELS=str(self.d / "els"), PLUMB=str(PLUMB), LOG=str(self.d / "mos-tpu.chnk")); (self.d / "els").mkdir(exist_ok=True)
        self.helpers = helpers.Helpers(self.bare)
    def say(self, *n): print("CHNK|utc-shot|" + "|".join(map(str, n)), flush=True)
    def bad(self, *n): self.rc = 125; self.say(*n, "exit=125")
    # the envelope of this moment
    def look(self):
        p = subprocess.run(["git", "ls-remote", "-q", os.environ["REPO_URL"], "refs/heads/*"], capture_output=True, text=True, timeout=60)
        if p.returncode: self.say("branches", "ls-remote", "exit=%d" % p.returncode, "the envelope stays"); return
        refs = dict(l.split("\t")[::-1] for l in p.stdout.splitlines() if not l.split("\t")[1].startswith("refs/heads/foldo1")); d = hashlib.sha256(repr(sorted(refs.items())).encode()).hexdigest()
        if d == self.seen: return
        if self.seen is None: r = subprocess.run(["bash", str(PLUMB / "activate.sh"), "bare"], capture_output=True, text=True)
        else: r = subprocess.run(["git", "-C", str(self.bare), "fetch", "-q", "--depth", "1", "--no-tags", "--filter=blob:none", "--prune", "origin", "+refs/heads/*:refs/heads/*", "^refs/heads/foldo1*", "^refs/heads/foldo1/*"], capture_output=True, text=True)
        if r.returncode: self.say("branches", "fetch", "exit=%d" % r.returncode, "the envelope stays"); return
        try: [print(l, flush=True) for l in self.helpers.look()]
        except Exception as e: print("CHNK|helpers|unread|%s|the shots go on" % type(e).__name__, flush=True)
        old = self.ready[0] if self.ready else self.d / "none"; new = self.d / ("ymlc.%d" % (self.gen + 1))
        r = subprocess.run([sys.executable, str(PLUMB / "plumb.py"), "init", "--bare", str(self.bare), "--prev", str(old), "--out", str(new)], capture_output=True, text=True)
        if r.returncode: self.say("init", "exit=%d" % r.returncode, "the envelope stays"); return
        self.gen += 1; self.seen = d; code = re.search(r"init\|code\|(\w+)", r.stdout); head = refs.get("refs/heads/" + os.environ.get("HEAD_BRANCH", "@elihu3tz"), "0" * 40)[:8]; self.ready = (new, head)
        self.say("init", "a branch moved", "refs=%d" % len(refs), "code=%s" % (code[1] if code else "?"), "head=" + head, LABEL)
        for g in self.d.glob("ymlc.*"):
            if int(g.suffix[1:]) < self.gen - 1: shutil.rmtree(g, ignore_errors=True)
    def looker(self):
        while not self.stop.is_set():
            self.wake.wait(); self.wake.clear()
            if self.stop.is_set(): return
            try: self.look()
            except Exception as e: self.say("branches", repr(e)[:160], "the envelope stays")
            if not self.merged and self.fired > 2 and not self.others(): self.merge()   # the job before has ended
    def merge(self):
        """the lines of the job before stand before ours, and no shot is missing between the two."""
        g = self.d / "prev"; shutil.rmtree(g, ignore_errors=True); g.mkdir()
        if subprocess.run(self.a.prev, shell=True, env=dict(os.environ, PREV_DIR=str(g)), capture_output=True).returncode: return
        f = next(iter(g.rglob("runs.chnk")), None)
        if f: self.before = f.read_text("utf-8").splitlines()[-KEEP:]
        self.merged = True
    def lines(self):
        mine = self.runs.read_text("utf-8").splitlines() if self.runs.exists() else []
        if self.before is not None:
            key = lambda l: int(l.split("|")[2].rsplit(".", 1)[1]); have = {key(l) for l in mine}; was = [l for l in self.before if key(l) not in have]; low = min(have) if have else None; was = [l for l in was if low is None or key(l) < low]
            if was and low is not None: g = low - key(was[-1]) - 1; self.say("handover", "from=" + was[-1].split("|")[2], "to=" + mine[0].split("|")[2], "gap=%ds" % (g * TURN), "carried=%d" % len(was), LABEL)
            self.before = None; mine = was + mine; self.runs.write_text("\n".join(mine) + "\n", "utf-8")
        return mine
    def audit(self):
        """his two snippets on the lines of the clock; the counts are printed when one of them moved."""
        env = dict(os.environ, RUNNER_TEMP=str(self.runs.parent.parent.parent)); out = ""
        for f in ("audit.py", "abba.py"):
            p = subprocess.run([sys.executable, "-B", str(HERE / f)], env=env, capture_output=True, text=True, stdin=subprocess.DEVNULL); out += p.stdout
            if p.returncode: self.bad("audit", f, "exit=%d" % p.returncode)
        (self.d / "audit.txt").write_text(out, "utf-8"); return "|".join(re.findall(r"^(\w+=\d+)", out, re.M))
    def shot(self, s, late, meet, th):
        n = s // TURN; gap = 0 if self.n is None else (n - self.n - 1) * TURN; t0 = time.time(); fire = "%s.%d" % (self.a.id, n); env, head = self.ready; os.environ["ENVELOPE"] = str(env); man = json.loads((env / "manifest.json").read_text("utf-8"))
        pts = points.Points(self.d / "log.csv", "elihu3tz", ".els", PLUMB, os.environ, hour.chnk); buf = io.StringIO()
        with contextlib.redirect_stdout(buf): done = hour.envelope(man, pts)
        rc = next((r for i, r in done if r and not pts.went_on(i)), 0); pts.keep(); out = buf.getvalue(); (self.d / "last.chnk").write_text(out, "utf-8")
        for l in out.splitlines():
            if "!=" in l.replace("!=0", "") or "|point|" in l or rc: print(l, flush=True)
        log = self.d / "log.csv"; new = not log.exists()
        with log.open("a", encoding="utf-8", newline="") as f:
            w = csv.writer(f, lineterminator="\n"); new and w.writerow(["utc", "idle", "event", "status", "cause"]); [w.writerow([stamp(s), i, "activation root=elihu3tz .els fire=" + fire, "exit=%d" % r, pts.cause(i)]) for i, r in done]
        mine = self.lines(); sha = man["pack_sha256"]; last = mine[-1].rsplit("=", 1)[1] if mine else None; state = "BASELINE" if last is None else "SAME" if last == sha else "CHANGED"
        with self.runs.open("a", encoding="utf-8") as f: f.write("CHNK|RUN|%s|%s|YMLC_STATE=%s|YMLC_SHA256=%s\n" % (fire, head, state, sha))
        eq = re.search(r"mos-tpu\|assert\|end to start\|\d+\.\.1\|md5\+sha2\|==(\d+)\|!=(\d+)", out); mA = re.search(r"\|(0mA==0mA)", out); N = len(man["mos"]); ok = rc == 0 and gap == 0 and meet and bool(mA) and eq and eq[1] == str(N) and eq[2] == "0"
        self.n = n; self.first = self.first if self.first is not None else n; self.fired += 1; self.gaps += gap > 0; self.rc = self.rc if ok else 125
        self.say("fire=" + fire, "at=" + stamp(s), "theta=" + th, "VA %s VB" % ("==" if meet else "!="), "late=%.1fms" % (late / 1e6), "gap=%ds" % gap, "%s==%d" % (eq[1] if eq else "?", N), mA[1] if mA else "mA ?", self.helpers.state, "ymlc=%s|%s" % (sha[:12], state), "took=%.1fs" % (time.time() - t0), "exit=%d" % (rc if ok or rc else 125), LABEL)
        c = self.audit()
        if c.split("same_head_sha_changed", 1)[-1].split("|same_head_sha_same")[0] != self.sum or self.fired % 75 == 0: print("CHNK|audit|" + c + "|" + LABEL, flush=True)
        self.sum = c.split("same_head_sha_changed", 1)[-1].split("|same_head_sha_same")[0]; self.wake.set()
    def worker(self):
        while True:
            j = self.q.get()
            if j is None: return
            try: self.shot(*j)
            except Exception as e: self.bad("shot", "at=" + stamp(j[0]), repr(e)[:200])
    def others(self):
        if not self.a.others: return []
        p = subprocess.run(self.a.others, shell=True, capture_output=True, text=True); return [l.split("\t") for l in p.stdout.splitlines() if l.count("\t") == 2]
    def beside(self): self.next = any(slot(sec(c), e)[1] > self.end for _, c, e in self.others())
    def run(self):
        now = int(time.time()); a, b = slot(now, self.a.event); self.end = b; self.next = False
        for i, c, e in self.others():
            x, y = slot(sec(c), e)
            if min(y, b) - max(x, a) > 2 * TURN: self.say("WAIT", "the shots run", "id=" + i, "until=" + stamp(y), "exit=0"); return 0
        for g in (signal.SIGTERM, signal.SIGINT): signal.signal(g, lambda *_: self.stop.set())
        self.look()
        if not self.ready: self.bad("envelope", "none"); return self.rc
        os.environ["ENVELOPE"] = str(self.ready[0]); p = subprocess.run(["bash", str(self.d / "tpu/mount-tpu.sh")], capture_output=True, text=True)   # makes the python with jax, so the first shot is on its second
        if p.returncode: print(p.stdout[-1500:], p.stderr[-800:], flush=True); self.bad("the ring before the first shot", "exit=%d" % p.returncode); return self.rc
        ths = [threading.Thread(target=f, daemon=True) for f in (self.worker, self.looker)]; [t.start() for t in ths]; t0 = int(time.time()); s = max(a, (int(time.time()) // TURN + 1) * TURN); hard = now + self.a.hard * 60; k = Trigger(); stop = s + self.a.cycles * TURN if self.a.cycles else None
        self.say("start", "id=" + self.a.id, "first second=" + stamp(s), "slot to=" + stamp(b), "2*pi=%ds" % TURN, "shot at theta=3*pi/2", LABEL)
        while not self.stop.is_set():
            if s % TURN == 0 and (s == stop or s >= hard or s >= b and (self.next or not self.a.others)): break
            if s >= b - TURN and s % 30 == 0: threading.Thread(target=self.beside, daemon=True).start()
            d = s - time.time(); d > 0 and self.stop.wait(d)
            if self.stop.is_set(): break
            late = time.time_ns() - s * S
            if k(s): self.q.put((s, late, k.meet, k.th))
            s += 1
        if not k.ok: self.bad("wave", "VA+VB != 1, or a second was skipped")
        self.q.put(None); ths[0].join(); self.stop.set(); self.wake.set(); ths[1].join(90); c = self.audit() if self.fired else "NO_RUN_ROWS"
        want = 0 if self.first is None else self.n - self.first + 1; self.say("end", "id=" + self.a.id, "shots %d%s%d" % (self.fired, "==" if self.fired == want else "!=", want), "gaps=%d" % self.gaps, "last second=" + stamp(s - 1), "exit=%d" % self.rc, LABEL); print("CHNK|audit|" + c + "|" + LABEL, flush=True); return self.rc
if __name__ == "__main__":
    os.environ["TZ"] = "UTC"; time.tzset(); p = argparse.ArgumentParser(); p.add_argument("dir"); [p.add_argument("--" + n) for n in ("id", "others", "prev")]; p.add_argument("--event", default="push"); p.add_argument("--hard", type=float, default=340); p.add_argument("--cycles", type=int, default=0); sys.exit(Shots(p.parse_args()).run())
