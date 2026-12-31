"""The ring's blobs as two complementary fields: gitblob.gitignore and githistory.gitblob, in the line form of .gitignore and .githistory.
Owner, 2026-11-25: "חבר כעת את הgitignore והgithistory כשדות משלימים לקומוטציה" (plan/commute.py); 2026-12-26: "חבר בgitblob.gitignore וgithistory.gitblob".
gitblob -> gitignore : one not(ignore) line for each .mos of the ring, with its blob. A real ignore file, wired as core.excludesFile.
githistory -> gitblob: one commute line for each, with the commit that holds it.
One hop each way, no there-and-back: I(x) is read by git check-ignore, H(x) by git rev-parse <commit>:<path>. They commute when no path is in both.
Usage: fields.py write | check <repository>     (inside the ymlc.pack shell: code/rows.py). Exit: 0 every pair equal, 125 otherwise."""
import re, subprocess, sys
from pathlib import Path
sys.dont_write_bytecode = True
sys.path.insert(0, "code")
import fuse_machine_tpu as m
from rows import ROWS
HERE = Path(__file__).resolve().parent
G, H = HERE / "gitblob.gitignore", HERE / "githistory.gitblob"
WORD = '"חבר בgitblob.gitignore וgithistory.gitblob" (2026-12-26T23:23:36Z)'

def rows():
    return [(r["station"], r["path"], r["blob"], r.get("commit", m.MANIFEST["source_commit"])) for r in ROWS]

def write():
    g = ["# gitblob.gitignore: the blobs of the idles' ring, none ignored. Pair: githistory.gitblob (one crossing each).", "# At the owner's word: " + WORD]
    h = ["# githistory.gitblob: the same blobs, each with the commit that holds it. Pair: gitblob.gitignore (one crossing each).", "# At the owner's word: " + WORD]
    for s, p, b, c in rows():
        g += ["# not(ignore) %s -- idle %s, blob %s ⟶ githistory.gitblob" % (p, s, b), "!/" + p]
        h += ["# commute gitignore=%s|idle %s|blob %s ⟵ %s:%s" % (p, s, b, c, p)]
    G.write_text("\n".join(g) + "\n", encoding="utf-8"); H.write_text("\n".join(h) + "\n", encoding="utf-8")

def check(repo):
    differ = 0
    def eq(what, got, want):
        nonlocal differ; differ += got != want
        print("CHNK|fields|%s|%s%s%s" % (what, got, "==" if got == want else "!=", want), flush=True)
    git = lambda *a: subprocess.run(["git", "-C", repo, *a], capture_output=True, text=True, encoding="utf-8")
    g = dict(re.findall(r"^# not\(ignore\) (.+?) -- idle \S+, blob ([0-9a-f]{40}) ", G.read_text(encoding="utf-8"), re.M))
    h = {p: (b, c) for p, b, c, q in re.findall(r"^# commute gitignore=(.+?)\|idle \S+\|blob ([0-9a-f]{40}) ⟵ ([0-9a-f]{40}):(.+)$", H.read_text(encoding="utf-8"), re.M) if p == q}
    R = rows(); want = {p: b for _, p, b, _ in R}
    commits = list(dict.fromkeys(c for _, c in h.values()))
    f = git("fetch", "-q", "--depth", "1", "--filter=blob:none", "origin", *commits)
    if f.returncode: print("CHNK|fields|fetch|exit=%d|%s" % (f.returncode, f.stderr.strip()[:160]))
    eq("gitblob.gitignore|lines", len(g), len(R)); eq("githistory.gitblob|lines", len(h), len(R))
    both = neither = 0
    for s, p, b, _ in R:
        i = git("-c", "core.quotePath=false", "-c", "core.excludesFile=" + str(G), "check-ignore", "-q", "--no-index", "--", p).returncode == 0
        c = h.get(p, ("", ""))
        held = git("rev-parse", "-q", "--verify", "%s:%s" % (c[1], p)).stdout.strip()
        both += i and held == b; neither += not i and held != b
        eq("gitblob.gitignore|%s|%s" % (s, p), g.get(p), b)
        eq("githistory.gitblob|%s|%s" % (s, p), held, c[0])
    eq("one hop|gitignore,githistory", sorted(g.items()) == sorted((p, v[0]) for p, v in h.items()) == sorted(want.items()), True)
    eq("[I,H]|paths in both", both, 0); eq("paths in neither", neither, 0)
    print("CHNK|fields|differ|%d|exit=%d" % (differ, 125 if differ else 0)); return 125 if differ else 0

if __name__ == "__main__":
    if sys.argv[1:] == ["write"]: write()
    else: sys.exit(check(sys.argv[2]))
