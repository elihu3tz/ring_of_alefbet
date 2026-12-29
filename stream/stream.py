#!/usr/bin/env python3
"""stream.py: the console.log of the wave, without a stop. Owner, 2026-12-29 02:20Z:
  "רציף. אשמח בgit reflog על והשעון git log ואתה מעדכן stach או שמחובר למוניטור" / "אם נגיד הstash יהיה על גבי המעטפת כמקום אליו יורים זה יסתדר"
  and 02:24Z, with two pictures, a closed tube and an open line: "זה בערך ככה, עם גבול (stach מהירייה) ובלי / זה אומר שהשורש $elihu3tz בשני המקרים אבל במקרה בלי stash )בלי גבול) זה co author"
Our reading: the envelope is a git dir, as in git.cells "git --git-dir .envelope reflog|every move of a ref is kept" (dag/registry.cells: frame 0D=REFLOG, 0E=STASH).
  one fire = one bundle of the console.log = one entry of git stash = one line of git reflog stash
    its first parent is the commit the shot landed on. This is the form with the boundary: root=$elihu3tz|env=$els
  the same fire without the boundary = HEAD moves on, one line of git reflog HEAD: root=$elihu3tz|co-authored; console.live.log is the same open line, second by second
  02:28Z: "אפשר שיריה 8 תהיה ביט בקרה ומתואמת עם utc / המעקב הרציף הוא מחזורי pi בין הביטי בקרה" / "שהם היריה" / "וזה הstash"
  02:31Z: "תשתמש ביחסים 1/6 2/3 1/3 במקום 24/25, או שתחליט ש24 זה 0 ו25 1 / זה גם יכול להיות יריה/אין יריה ואז זה מחזורי 2pi כמו שאתה אוהב"
    one cycle of 2*pi = 6 s of UTC, six equal steps of 1 s. A shot may land at 1/6, 1/3 and 2/3 of the cycle (steps 1, 2, 4): shot = 1, no shot = 0. The boundary is step 6, counted once and as 1, not as 0:
    SCH-RING-RATIOS.els "על יחסים 1/6, 2/3, 1/3 כחוקיים ו1/2 ו0 ו2 כלא חוקיים. גם קבוצה ריקה זה חוקי. סגירה זה 1 או pi".
    three places give 8 values. Our reading: cycle after cycle they are 1,2,...,7 and then 0, and the eighth is the control bit: 0 == 1^2^3^4^5^6^7, the empty set, on the boundary,
    as in room:dialogue/src/profiles.ts "seven data bits ... one control bit ("missing") first or last". So a control bit falls every 48 s, 75 times an hour, from 00:00:00 UTC.
  02:31Z: "אבל זה גם אמור להיות מתואם עם e^s=log(s) תעקבו" / "עם שורש שלי"
    s = i*pi*C, here with C the clock's own count of pi cycles (our reading: 2*pi in 6 s, C = 2*cycle + step/3). After one cycle e^s is back and log is one branch on: log(e^s) = s - 2*pi*i*branch.
    A = s*e^(-s), with its phase, gives A*e^s = s by definition; what is left of log(s/A) = s is the branch alone, whole turns, read from log itself. At the boundary it equals the cycles closed since 1970.
    The logistic C goes up and comes back, so it turns no branch; it stays in the wave, C and error rows.
    one stash entry = what lies between two control bits, with the one that closes it.
  02:43Z: "טרנסצדנטי זה els וnot(טרנסצדנטי). זה ubuntu/סביבה של קלוד": a value in pi, e, log or i carries env=$els, and so does the boundary; what was measured on the clock or written as a decimal
    stands in a row or field of its own with env=ubuntu. Where C has both, the row "decimal" gives the decimal and its gap from the transcendental one: the rounding of the ubuntu side, not the error of the formula.
  02:43Z: "זה מתאים לתיאוריה האלגברית שלא פוגשות טרנסצדנטי": a bare ratio is algebraic, so on an env=$els row the places are written with pi. At a ratio C the value e^(i*pi*C) is a root of unity,
    algebraic, while i*pi*C is transcendental: the two never meet there, and the error is always left (ratios.py). The control row keeps both forms of the boundary, e^(2*pi*i) == 1 and e^(i*pi) == -1.
  the clock = git log --first-parent clock: one tick a control bit, at its own UTC second; a tick's second parent is the stash entry, so the ref below carries the stash, and the reflog is rebuilt from it
  the ref = refs/stream/console.log/clock, beside refs/stream/dict.log/<n>: not a branch, so the hourly plumbing, which reads refs/heads, does not see it
A line depends on its UTC second alone, so two shooters write the same bundle byte for byte. The one before goes on until the one after has landed a bundle: no second is left out between them.
  stream.py shoot <url> <dir> <id> [--minutes N] [--lead N] [--next CMD] [--hard N] [--guard] [--after ID]
    --after   the shooter that asked for this one: its bundles are no reason to step down, it ends by itself
    --minutes how long to shoot; at N-lead CMD starts the next shooter; --hard the last minute whatever happens; --guard start only if the clock has stopped
Exit: 0, or 125 when a bundle landed by another shooter differs."""
import argparse, hashlib, math, os, queue, re, signal, subprocess, sys, threading, time
from fractions import Fraction as F
from pathlib import Path
import mpmath as mp, numpy as np
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import transcend as T; W = T.W
STASH, OPEN, UBUNTU = "|root=$elihu3tz|env=$els", "|root=$elihu3tz|co-authored|env=$els", re.compile(r"CHNK\|(fft|decimal)\|")
LABEL = re.compile(r"\|(root=\$elihu3tz|co-authored)(\|co-authored)?(\|env=(\$els|ubuntu))?(?=\||$)")
def label(s, form): return LABEL.sub(lambda _: form.replace("env=$els", "env=ubuntu") if UBUNTU.search(s) else form, s, count=1)
REF, S = "refs/stream/console.log/clock", 10**9; CTL, CYCLE, PLACES = 8, 6, {1: "1/6", 2: "1/3", 4: "2/3"}; AT = {**{k: "2*pi*" + p for k, p in PLACES.items()}, CYCLE: "2*pi"}; BUNDLE = CTL * CYCLE; TICK = .02
WHO = {"AUTHOR": "elihu3tz", "COMMITTER": "els"}   # "אם זה משהו שטורגר מהגבול אז זה els עם root $elihu3tz"
stamp = lambda s: W.stamp(s * S, 0)
def where(sec): return (sec - 1) // CYCLE, (sec - 1) % CYCLE + 1
def value(n): return (n + 1) % CTL
def xor(v):
    x = 0
    for i in v: x ^= i
    return x
def shots(n): return "".join(str(value(n) >> i & 1) for i in range(len(PLACES)))
def turn(n, k):
    """s at step k of cycle n: (A*e^s == s, log(s/A)+2*pi*i*branch == s, the branch, both rests of A=1 inside the cycle as written)."""
    I, x = mp.mpc(0, 1), mp.pi * k / 3; z = I * mp.pi * (2 * n + mp.mpf(k) / 3); A = z * mp.exp(-z); l = mp.log(z / A); N = int(mp.nint((z - l).imag / (2 * mp.pi))); near = lambda a, b: bool(abs(a - b) < T.TOL)
    return near(A * mp.exp(z), z), near(l + 2 * mp.pi * I * N, z), N, near(mp.exp(I * x) - I * x, mp.cos(x) + I * (mp.sin(x) - x)) and near(mp.log(I * x) - I * x, mp.log(x) + I * (mp.pi / 2 - x))
def peaks(ns):
    """the FFT peak of the wave with its sign and of its size, from the instants the clock was really read over one bundle."""
    c = np.cos(2 * np.pi * (ns % (CYCLE * S)) / (CYCLE * S)); return tuple(F(1 + int(np.argmax(np.abs(np.fft.rfft(x))[1:])), BUNDLE) for x in (1 / (1 + np.exp(W.K * c)), 1 / (1 + np.exp(-W.K * np.abs(c)))))
WANT = (F(1, 6), F(1, 3))
def rows(sec, peaks=None):
    """the rows of one UTC second, labelled as the open line; what lands in the stash is relabelled by label()."""
    n, k = where(sec); th = T.ang(k, 3); c = T.num(T.C(th)); c2 = T.num(T.C(th + "+pi")); e, u = mp.expj(mp.pi * c), mp.mpc(0, mp.pi * c); A = mp.pi * c * mp.expj(mp.pi / 2 - mp.pi * c); half = mp.mpf(1) / 2
    near = lambda a, b: bool(abs(a - b) < T.TOL); x, y, z = near(A * e, u), near(mp.log(u / A), u), near(mp.pi * (half - c2), -mp.pi * (half - c)); o = []
    T.say(near(c2, 1 - c), "wave", "theta=" + th, "C=" + T.C(th), who=T.OURS, out=o); T.say(x and y, "C", "A=pi*C*e^(i*(pi/2-pi*C))", "A*e^(i*pi*C) %s i*pi*C" % T.sign(x), "log(i*pi*C/A) %s i*pi*C" % T.sign(y), out=o)
    T.say(z, "error", "A=pi*C", "i*(pi/2-pi*C)", "at theta+pi %s with the sign turned" % T.sign(z), out=o)
    if k in PLACES: T.say(True, "shot", "cycle=%d" % n, "at=" + AT[k], "shot=" + shots(n)[list(PLACES).index(k)], out=o)
    if k in PLACES or k == CYCLE:
        a, b, N, left = turn(n, k); T.say(a and b and N == n + (k > 3), "s", "s=i*pi*(2*%d+%s)" % (n, F(k, 3)), "A=s*e^(-s)", "A*e^s %s s" % T.sign(a), "log(s/A)+2*pi*i*branch %s s" % T.sign(b), "branch=%d" % N, out=o)
        T.say(left, "left", "A=1, x=%s" % th, "e^(i*x)-i*x == cos(x)+i*(sin(x)-x)", "log(i*x)-i*x == log(x)+i*(pi/2-x)", out=o)
    if k == CYCLE: T.say(True, "boundary", "cycle=%d" % n, "at=" + AT[CYCLE], "shots=" + shots(n), "value=%d" % value(n), out=o)
    if sec % BUNDLE == 0:
        v = [value(n - i) for i in range(CTL - 1, -1, -1)]; T.say(xor(v[:-1]) == v[-1] and abs(mp.expjpi(1) + 1) < T.TOL and abs(mp.expjpi(2) - 1) < T.TOL, "control", "frame=%d" % (n // CTL), "values=%s+%d" % (",".join(map(str, v[:-1])), v[-1]), "XOR of 7 == value 8", "e^(2*pi*i) == 1", "e^(i*pi) == -1", out=o)
        th = T.ang(sec % 3600); T.say(True, "wave of the hour", "theta=" + th, "C=" + T.C(th), out=o)
        for q, p in [*PLACES.items(), (CYCLE, "1")]:
            c = T.num(T.C(T.ang(q, 3))); d = "%.12f" % float(c); T.say(True, "decimal", "C at %s" % p, d, "gap to 1/(1+(40000*log(2))^cos(%s))=%s" % (T.ang(q, 3), mp.nstr(mp.mpf(d) - c, 3)), out=o)
    if peaks: T.say(peaks == WANT, "fft", "%d s of the clock" % BUNDLE, "with its sign: peak=%sHz" % peaks[0], "size alone: peak=%sHz" % peaks[1], out=o)
    return ["C  %s   %s\n" % (stamp(sec), label(s, OPEN)) for s in o]
BASE = "== console.log ==\n"
class Envelope:
    def __init__(self, d, url):
        self.d, self.url = Path(d), url; self.tree = self.d / "els"; self.env = dict(os.environ, GIT_DIR=str(self.d.resolve() / ".envelope"), GIT_WORK_TREE=str(self.tree.resolve()), GIT_CONFIG_GLOBAL="/dev/null", GIT_TERMINAL_PROMPT="0")
        for k, n in WHO.items(): self.env["GIT_%s_NAME" % k] = n; self.env["GIT_%s_EMAIL" % k] = n + "@users.noreply.github.com"
        if not (self.d / ".envelope").exists():
            self.tree.mkdir(parents=True, exist_ok=True); self.git("init", "-q", "-b", "envelope"); (self.tree / "console.log").write_text(BASE); self.git("add", "-f", "console.log"); self.git("commit", "-q", "-m", "envelope", at=0); self.git("update-ref", "refs/heads/clock", "HEAD", at=0); self.git("symbolic-ref", "HEAD", "refs/heads/clock")
        self.base = self.out("rev-parse", "envelope")
    def git(self, *a, at=None, ok=True, data=None):
        e = dict(self.env, GIT_AUTHOR_DATE="@%d +0000" % at, GIT_COMMITTER_DATE="@%d +0000" % at) if at is not None else self.env
        p = subprocess.run(["git", *a], env=e, cwd=self.tree, input=data, capture_output=True, text=True)
        if ok and p.returncode: raise RuntimeError("git %s: exit=%d %s" % (a[0], p.returncode, p.stderr.replace(self.url, "<url>")[-300:]))
        return p
    def out(self, *a, **k): return self.git(*a, **k).stdout.strip()
    def tip(self, depth=72):
        """the landed clock, one circle of it; None when nothing has landed yet."""
        p = self.git("fetch", "-q", "--no-tags", "--depth=%d" % depth, self.url, "+%s:refs/remotes/landed" % REF, ok=False)
        if p.returncode:
            if "couldn't find remote ref" in p.stderr: return None
            raise RuntimeError("fetch: exit=%d" % p.returncode)
        return self.out("rev-parse", "refs/remotes/landed")
    def ticks(self, tip, n=60):
        """[(tick, stash entry, fields)] oldest first."""
        r = []
        for l in self.out("log", "--first-parent", "-n%d" % n, "--format=%H|%P|%s", tip).splitlines():
            h, p, m = l.split("|", 2)
            if m.startswith("CHNK|fire|wave|"): r.append((h, p.split()[-1], fields(m)))
        return r[::-1]
    def move(self, c, m, at):
        """the open line: HEAD goes to the tick, git reflog HEAD keeps the move."""
        self.git("update-ref", "-m", label(m, OPEN), "HEAD", c, at=at); self.git("read-tree", "-u", "--reset", "HEAD")
    def restash(self, ticks):
        """both lines as they were, rebuilt from the clock alone: git stash store and HEAD, entry by entry, each at its own time."""
        for c, w, _ in ticks: m, at = self.out("log", "-1", "--format=%s", w), int(self.out("log", "-1", "--format=%ct", w)); self.git("stash", "store", "-q", "-m", m, w, at=at); self.move(c, self.out("log", "-1", "--format=%s", c), at)
def fields(m): return dict(x.split("=", 1) for x in m.split("|") if "=" in x)
def sec(t): return int(time.mktime(time.strptime(t, "%Y-%m-%dT%H:%M:%SZ"))) - time.timezone
class Shooter:
    def __init__(self, a): self.a = a; self.E = Envelope(a.dir, a.url); self.q = queue.Queue(); self.stop = threading.Event(); self.rc = 0; self.mine = self.theirs = 0; self.end = None; self.over = False
    def say(self, *n): print("CHNK|stream|" + "|".join(map(str, n)), flush=True)
    def land(self, lines, a, b, late, on):
        E, text = self.E, "".join(label(l, STASH) for l in lines); wait = 5 if time.time() > self.end and not self.stop.is_set() else 0; other = None
        for turn in range(wait + 6):
            tip = E.tip(); t = E.ticks(tip) if tip else []; last = t[-1][2] if t else None; hit = [x for x in t if x[2]["from"] == stamp(a)]
            if hit: other = hit[-1]; break
            if turn < wait: time.sleep(3); continue                                          # past its time: the next shooter lands first, if it is there
            gap = a - sec(last["to"]) - 1 if last else 0; at = b; whole = on == b - a + 1
            if tip and E.out("rev-parse", "HEAD") != tip: E.restash([x for x in t if E.git("merge-base", "--is-ancestor", x[0], "HEAD", ok=False).returncode])
            m = "CHNK|fire|wave|id=%s|from=%s|to=%s|rows=%d|sha2=%s|gap=%ds|exit=%d%s|on time=%d/%d|late=%dus|env=ubuntu|%s" % (self.a.id, stamp(a), stamp(b), len(lines), hashlib.sha256(text.encode()).hexdigest()[:16], gap, 0 if gap == 0 and whole else 125, STASH, on, b - a + 1, late // 1000, T.RAN)
            (E.tree / "console.log").write_text(text, encoding="utf-8"); E.git("stash", "push", "-q", "-m", m, at=at); w = E.out("rev-parse", "refs/stash")
            c = E.out("commit-tree", w + "^{tree}", "-p", "HEAD", "-p", w, "-m", m, at=at)
            if E.git("push", "-q", E.url, c + ":" + REF, ok=False).returncode == 0: E.move(c, m, at); self.mine += 1; self.theirs = 0; self.say("landed", m[15:]); return
            E.git("stash", "drop", "-q"); time.sleep(.5)
        if not other: self.rc = 125; self.say("not landed", stamp(a), "exit=125"); return
        same = E.out("show", other[1] + ":console.log") == text.strip(); self.theirs += other[2]["id"] != self.a.after; self.say("landed by", other[2]["id"], stamp(a), "the same bundle, two shooters", "sha2 " + ("==" if same else "!= exit=125")); self.rc = self.rc or (0 if same else 125)
        if time.time() > self.end or self.theirs > 2: self.over = True
    def worker(self):
        while True:
            j = self.q.get()
            if j is None: return
            try: self.land(*j)
            except Exception as e: self.rc = 125; self.say("exception", repr(e)[:300], "exit=125")
    def sample(self, read, a):
        """the clock itself, read every 20 ms."""
        i = 0
        while not self.over:
            d = a + i * TICK - time.time(); d > 0 and time.sleep(d); read.append(time.time_ns()); i = max(i + 1, int((time.time() - a) / TICK))
    def run(self):
        a = self.a; tip = self.E.tip(); t = self.E.ticks(tip) if tip else []
        if t: age = int(time.time()) - sec(t[-1][2]["to"]); self.say("clock", "last tick to=" + t[-1][2]["to"], "id=" + t[-1][2]["id"], "age=%ds" % age)
        if a.guard and t and age < 2 * BUNDLE + 60: self.say("guard", "the clock is running", "WAIT", "exit=0"); return 0
        self.E.restash(t) if t else None; w = threading.Thread(target=self.worker); w.start(); s = (int(time.time()) // BUNDLE + 1) * BUNDLE + 1; t0 = s; self.end = t0 + math.ceil(a.minutes * 60 / BUNDLE) * BUNDLE; nxt = self.end - a.lead * 60; hard = t0 + a.hard * 60
        for g in (signal.SIGTERM, signal.SIGINT): signal.signal(g, lambda *_: self.stop.set())
        self.say("start", "id=" + a.id, "first=" + stamp(s)); buf, first, late, on = [], s, 0, 0; read = []; sampler = threading.Thread(target=self.sample, args=(read, s - 1), daemon=True); sampler.start(); live = open(self.E.d / "console.live.log", "a", encoding="utf-8")
        while not self.stop.is_set() and not self.over and s < hard:
            d = s - time.time(); d > 0 and time.sleep(d); now = time.time_ns() - s * S; late = max(late, now); on += now < S; p = None   # on time: written inside its own step
            if s % BUNDLE == 0: ns = np.array(read[:]); p = peaks(ns[(ns >= (s - BUNDLE) * S) & (ns < s * S)]) if s - first == BUNDLE - 1 else (0, 0); del read[:len(ns)]
            o = rows(s, p); buf += o; live.writelines(o); live.flush(); sys.stdout.writelines(o); sys.stdout.flush()
            if a.next and s >= nxt: subprocess.Popen(a.next, shell=True, start_new_session=True); self.say("next", "asked for at " + stamp(s)); nxt = s + 600
            s += 1
            if s % BUNDLE == 1: self.q.put((buf, first, s - 1, late, on)); buf, first, late, on = [], s, 0, 0
        if self.stop.is_set() and buf: self.q.put((buf, first, s - 1, late, on))
        self.q.put(None); w.join(); self.say("end", "id=" + a.id, "landed=%d" % self.mine, "last second=" + stamp(s - 1), "exit=%d" % self.rc); return self.rc
if __name__ == "__main__":
    p = argparse.ArgumentParser(); q = p.add_subparsers(dest="do", required=True).add_parser("shoot"); [q.add_argument(x) for x in ("url", "dir", "id")]
    for n, v in (("minutes", 330), ("lead", 10), ("hard", 350)): q.add_argument("--" + n, type=float, default=v)
    q.add_argument("--next"); q.add_argument("--after", default=""); q.add_argument("--guard", action="store_true"); os.environ["TZ"] = "UTC"; time.tzset(); sys.exit(Shooter(p.parse_args()).run())
