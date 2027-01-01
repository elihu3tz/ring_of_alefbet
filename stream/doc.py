#!/usr/bin/env python3
"""doc.py: one commit that documents, instead of one for every shot. Owner, 2026-12-29 03:19Z:
  "בלי להחליף, העבר לgitignore וככה תשמור על טוקנים" / "תוכל לתעד בגיטהאב בקומיטים לפי הלוגיקה שלינדתי את ההלפרים בreflog וstash על גבי המעטפת ymlc.pack עם חצימות sha1 וייצוג של קלוד כלשהו? כי גם הצד השני נבנה כזה"
The envelope is a git dir; its stash entry holds gitnote.txt and the agent as order/pack.py writes it (zlib level 0 in base 85). It goes to GitHub as ymlc.pack, a git packfile, with both reflogs beside it.
The crossing (our reading: nothing in the namespace defines it): the stash entry names the sha1 of the commit before it on GitHub, and the commit names the sha1 of the stash entry. The next entry names this commit, and so on:
two chains, and each holds the sha1 of the other. One sha1 changed on either side is seen from the other.
  doc.py make <envelope dir> <gitnote.txt> <agent.zlib.b85> <commit before> <n> <utc second> <out dir>   writes ymlc.pack, ymlc.pack.head, reflog, the two files and commit.txt, the lines for the commit
  doc.py check <git dir> <commit>    exit 0 every pair ==, 125 otherwise"""
import hashlib as H, os, re, subprocess, sys, tempfile, time
from pathlib import Path
sys.dont_write_bytecode = True; here = Path(__file__).resolve().parent; sys.path[:0] = [str(here), str(here.parent / "order")]
AT = "stream/doc/"; FILES = ("gitnote.txt", "plumbing.zlib.b85"); LAB = "|root=$elihu3tz|env=$els"
f = lambda m: dict(re.findall(r"(\w+)=([^\s|]+)", m))
def make(d, note, agent, before, n, at, out):
    import stream as S
    E = S.Envelope(d, ""); out = Path(out); out.mkdir(parents=True, exist_ok=True); at = int(at)
    for x, s in zip(FILES, (note, agent)): (E.tree / x).write_bytes(Path(s).read_bytes()); E.git("add", "-f", "-N", x); (out / x).write_bytes(Path(s).read_bytes())
    m = "CHNK|doc|n=%s|names=%s|gitnote=%s|agent=%s%s" % (n, before, *(E.out("hash-object", x) for x in FILES), LAB)
    for x in FILES: E.git("add", "-f", x)
    old = E.git("rev-parse", "-q", "--verify", "refs/stash", ok=False).stdout; E.git("stash", "push", "-q", "-m", m, at=at); w = E.out("rev-parse", "refs/stash")
    if w == old.strip(): sys.exit(print("CHNK|doc|make|the gitnote says nothing new, no entry|exit=125") or 125)
    c = E.out("commit-tree", w + "^{tree}", "-p", "HEAD", "-p", w, "-m", m, at=at); E.move(c, m, at)
    ids = E.out("rev-list", "--objects", "refs/stash", "HEAD") + "\n"
    (out / "ymlc.pack").write_bytes(subprocess.run(["git", "pack-objects", "-q", "--stdout"], input=re.sub(r" .*", "", ids).encode(), env=E.env, cwd=E.tree, capture_output=True, check=True).stdout); (out / "ymlc.pack.head").write_text(w + "\n")
    log = "".join("%s %s\n" % (k, l) for k, r in (("stash", "refs/stash"), ("HEAD", "HEAD")) for l in (Path(d) / ".envelope/logs" / r).read_text("utf-8").splitlines() if "CHNK|doc|" in l); (out / "reflog").write_text(log, encoding="utf-8")
    (out / "commit.txt").write_text("doc=%s stash=%s\nnames=%s\nreflog=%s\n" % (n, w, before, E.git("hash-object", "--stdin", data=log).stdout.strip())); print("CHNK|doc|make|n=%s|stash=%s|names=%s%s|exit=0" % (n, w, before, LAB))
def check(g, c):
    git = lambda *a, i=None, e=None: subprocess.run(["git", "--git-dir", str(g), *a], input=i, capture_output=True, env=e); bad = 0
    def eq(n, x, y): nonlocal bad; bad += x != y; print("CHNK|doc|%s|%s%s%s%s" % (n, x, "==" if x == y else "!=", y, LAB if x == y else ""))
    show = lambda p: git("show", "%s:%s%s" % (c, AT, p)).stdout; m = f(git("log", "-1", "--format=%B", c).stdout.decode()); head = show("ymlc.pack.head").decode().strip(); log = show("reflog")
    with tempfile.TemporaryDirectory() as d:
        o = lambda *a, i=None: subprocess.run(["git", "--git-dir", d, *a], input=i, capture_output=True); o("init", "-q", "--bare"); eq("ymlc.pack opens, every object by its sha1", o("index-pack", "--stdin", "--strict", i=show("ymlc.pack")).returncode, 0)
        w = o("log", "-1", "--format=%B", head).stdout.decode().strip(); s = f(w)
        eq("the commit names the stash entry", m.get("stash"), head); eq("the stash entry names the commit before", s.get("names"), m.get("names")); eq("the commit before is on the way here", git("merge-base", "--is-ancestor", s.get("names", "0"), c + "^").returncode, 0); eq("number", s.get("n"), m.get("doc"))
        L = [l.split(" ", 1) for l in log.decode().splitlines()]; k = {n: [l for q, l in L if q == n] for n in ("stash", "HEAD")}; eq("reflog", H.sha1(b"blob %d\0" % len(log) + log).hexdigest(), m.get("reflog"))
        eq("reflog stash, last line", (k["stash"] or ["- -"])[-1].split(" ")[1], head); eq("reflog stash, its words", (k["stash"] or ["\t"])[-1].split("\t")[-1], w); eq("reflog HEAD on the stash", o("rev-parse", (k["HEAD"] or ["- -"])[-1].split(" ")[1] + "^2").stdout.decode().strip(), head)
        for x, n in zip(FILES, ("gitnote", "agent")):
            a, b = show(x), o("show", "%s:%s" % (head, x)).stdout; h = H.sha1(b"blob %d\0" % len(a) + a).hexdigest(); eq(n + " sha1", h, s.get(n))
            for t in ("sha3_256", "md5", "sha256"): eq("%s %s" % (n, t), H.new(t, a).hexdigest(), H.new(t, b).hexdigest())
        import pack; r = pack.unpack(show(FILES[1])); eq("agent opens by order/pack.py", bool(r) and (r[0]["root"], r[0]["env"]), ("$elihu3tz", "$els"))
    print("CHNK|doc|check|%s|!=%d|exit=%d" % (c[:12], bad, 125 if bad else 0)); return 125 if bad else 0
if __name__ == "__main__":
    os.environ["TZ"] = "UTC"; time.tzset(); a = sys.argv[1:]
    if a[:1] == ["make"] and len(a) == 8: make(*a[1:])
    elif a[:1] == ["check"] and len(a) == 3: sys.exit(check(*a[1:]))
    else: sys.exit(__doc__)
