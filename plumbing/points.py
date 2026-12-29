"""points.py: the points where the clock goes on although the result is not the last $status. Owner, 2026-12-29 00:28Z:
  "אם התוצאה יוצאת גם 255-$status או 256-$status או 254-$status השעון יכול להמשיך, רק לשים לב בנקודות האלה להחלפה של משהו"
In the namespace: 255-$status in .github/workflows/identity.yml (the other row than elihu3tz) and REVERSE(status) = 255-status in frame.shc;
(256-k) mod 256 = NOT(k)+1 in room:exit/unified_exit.ts.user. 254-$status was not found there; it is taken as written, mod 256.
Our reading: $status = the exit of the same idle in the last fire that went on (0 when there is none), and "the swap of something" =
whatever in Points.now is not what it was in the fire before. 125 (md5 or sha2 differs) is never such a point."""
import csv, hashlib, json, platform
from pathlib import Path
FORMS = (255, 256, 254)
MARK = "-$status of "

def form(status, result):
    """255, 256 or 254 when result == form - status (mod 256); None otherwise."""
    return next((f for f in FORMS if (f - status) % 256 == result), None)

def sha(p):
    p = Path(p); return hashlib.sha256(p.read_bytes()).hexdigest()[:16] if p.is_file() else "none"

class Points:
    def __init__(self, log, root, route, here, env, chnk):
        self.log, self.chnk, self.file, self.at = log, chnk, Path(env["STATE"]) / "points.json", {}
        self.last = {}   # idle -> (exit, cause) of the last fire that went on
        if log.exists():
            for r in csv.DictReader(log.open(encoding="utf-8")):
                if r["event"].startswith("activation root=" + root) and r["status"].startswith("exit="):
                    x = int(r["status"][5:])
                    if x == 0 or MARK in r["cause"]: self.last[r["idle"]] = (x, r["cause"])
        e = Path(env["ENVELOPE"]); st = Path(env["STATE"])
        self.now = {"root": root, "route": route, "ymlc.pack": sha(e / "ymlc.pack"), "manifest": sha(e / "manifest.json"), "python": platform.python_version(),
                    **{f.name: sha(f) for f in sorted(here.glob("*")) if f.is_file()}, **{"tpu/" + f.name: sha(f) for f in sorted((st / "tpu").glob("*")) if f.suffix in (".sh", ".py")}}
        try: self.before = json.loads(self.file.read_text("utf-8"))
        except (OSError, ValueError): self.before = None

    def swapped(self):
        if self.before is None: return None
        return [k for k in sorted({**self.before, **self.now}) if self.before.get(k) != self.now.get(k)]

    def goes_on(self, idle, result):
        status, cause = self.last.get(idle, (0, ""))
        if result == status and (result == 0 or MARK in cause):
            if result: self.at[idle] = "still " + cause.removeprefix("still ")
            return True
        f = None if result == 125 else form(status, result)
        if f is None: return result == 0
        w = self.swapped(); what = "no earlier fire to compare" if w is None else " ".join(w) or "nothing in %d fields" % len(self.now)
        self.at[idle] = "%d%s%d; swapped: %s" % (f, MARK, status, what)
        self.chnk("point", idle, "exit=%d" % result, "%d-$status" % f, "$status=%d" % status, "%d==%d" % ((f - status) % 256, result), "goes on")
        for k in w or []: self.chnk("point", idle, "swap", k, "%s!=%s" % (self.before.get(k), self.now.get(k)))
        if not w: self.chnk("point", idle, "swap", what)
        return True

    def went_on(self, idle): return idle in self.at
    def cause(self, idle): return self.at.get(idle, "")
    def keep(self): self.file.write_text(json.dumps(self.now, indent=0) + "\n", "utf-8")
