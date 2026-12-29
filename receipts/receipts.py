#!/usr/bin/env python3
"""receipts.py REPO GATE_LINE_SH: one receipt for each new CHNK line, appended to talk/dot-receipts.cells.
Two files are read, each from its own base line: talk/dot-handshake.cells (the agents) and talk/dot.cells (DOT). A receipt names its file;
the first one, 62a8c2a, was written before the split and stands for talk/dot-handshake.cells.
A receipt is final: it says what a check returned, never a decision, an approval or an answer.
  returned  what the check returned: 0 ==, 125 !=, any other value is not decided (handshake/chnk-handshake.mlc on chunkic)
  exit      the exit of the step that wrote the receipt; the push is its last act, so a receipt that is on the branch has exit=0
Rule here: a line with the field suffix.xof goes to order/gate_line.sh of @elihu3tz, the one definition of that gate.
A line of DOT (DOT, gheppeto, ג׳פטו, or his agent פרדי) that has no rule gets returned=127, rule not found; another agent's line without a rule gets no receipt.
In talk/dot.cells a line without from= is DOT's; a line that names who relayed the next one carries from= of that agent.
No receipt for a receipt, for the lines before base, or twice for one line: lines and receipts are counted by file and sha2, so a run that was skipped is made up by the next.
The lines are data: they reach the gate as a file, and a receipt repeats only the sender's name, in letters, digits, dot, dash, underscore and geresh.
to= is the name the line gives itself; it is not a check of who pushed it.

The circle, the owner's words of 2026-12-29:
  04:41:12Z "sha1 למי שפתח בקשה, sha3 קבלה עם sha1, sha256 זה סגירה והחזרת קבלה. sha2 זה אם המענה לא מספק וחוזר לעוד סבב"
  04:42:02Z "md5 החזרת קבלה חתומה וsha256 סגירה על ידי מי שםתח"
A step is a line of either file: CHNK|circle|step=<sha1,sha3,md5,sha256 or sha2>|by=<who did it>|ref=<digest of the step before>|<step>=<digest>
  order    sha1 > sha3 > md5 > sha256; sha2 stands in the place of md5, and a new sha3 follows it.
  ref      sha1 has none. A sha3 always holds the sha1, so after sha2, which has no digest, the ref is the sha1 again.
  digest   the last field, over the line's own bytes from CHNK up to, not including, the | before that field, UTF-8, no newline.
           These bytes are a choice of an agent (handshake-helper), not the owner's definition. sha3 is SHA3-256, as in order/order.sh of @elihu3tz.
  sha2     by name only: the owner has not defined a digest for it, and a line that gives one is not decided.
  opening  CHNK|msg|utc=..|from=..|id=..|..payload=.. is a sha1 step by from=; id is SHA1 of CHNK, utc, from and payload with 0x00 between them.
This file checks and signs nothing: a step gets returned=0, 125 when its digest is !=, its ref is a step that is not the one before,
or a sha256 is not by= the one who opened, and 2 when a step is missing or the record is bad; why= says which. circle= is the sha1 of the circle.
Steps of the two files are put in order by their ref, and a step counts only after its receipt with returned=0.
In a receipt the checksums of the line are sum.md5= and sum.sha256=, so that they are not read as steps; the first receipt has the names md5= and sha2=."""
import collections, hashlib, os, re, subprocess, sys, tempfile
AGENTS, OWN, OUT, REF = "talk/dot-handshake.cells", "talk/dot.cells", "talk/dot-receipts.cells", "refs/heads/handshake/dot"
DOT = {"dot", "gheppeto", "ג׳פטו", "פרדי"}
NAME = r"[\w.׳-]{1,40}"
HASH = {"sha1": hashlib.sha1, "sha3": hashlib.sha3_256, "md5": hashlib.md5, "sha256": hashlib.sha256}
NEXT = {"sha1": ("sha3",), "sha3": ("md5", "sha2"), "sha2": ("sha3",), "md5": ("sha256",), "sha256": ()}
sha2 = lambda b: hashlib.sha256(b).hexdigest()

def step(line):
    """None when the line is no step, else (step, by, ref, digest given, digest computed); by is None in a bad record."""
    f = line.decode("utf-8", "replace").split("|")
    if f[1:2] == ["msg"]:
        m = re.fullmatch(rb"CHNK\|msg\|utc=([^|]+)\|from=([^|]+)\|id=([0-9a-f]{40})\|(?:bytes=(\d+)\|)?payload=(.*)", line, re.S)
        if not m: return ("sha1", None, None, None, None) if any(x.startswith("id=") for x in f) else None
        by = m[2].decode("utf-8", "replace"); ok = re.fullmatch(NAME, by) and (m[4] is None or int(m[4]) == len(m[5]))
        return "sha1", by if ok else None, None, m[3].decode(), hashlib.sha1(b"\0".join([b"CHNK", m[1], m[2], m[5]])).hexdigest()
    get = lambda k: [x[len(k) + 1:] for x in f if x.startswith(k + "=")]
    s, by, ref = get("step"), get("by"), get("ref")
    if f[1:2] != ["circle"] and not (s and s[0] in NEXT): return None
    if len(s) != 1 or s[0] not in NEXT: return "?", None, None, None, None
    s = s[0]; bad = s, None, None, None, None
    if len(by) != 1 or not re.fullmatch(NAME, by[0]) or len(ref) != (s != "sha1"): return bad
    if s == "sha2": return bad if get("sha2") else (s, by[0], ref[0], None, None)
    head, _, last = line.rpartition(b"|"); h = HASH[s](head).hexdigest()
    if len(get(s)) != 1 or not re.fullmatch(r"%s=[0-9a-f]{%d}" % (s, len(h)), last.decode("utf-8", "replace")): return bad
    return s, by[0], ref[0] if ref else None, last.decode().split("=")[1], h

class Circles:
    def __init__(self): self.at = {}  # digest of a step -> its circle
    def take(self, line):
        """(returned, why, circle) of a step; a step that returns 0 moves its circle on."""
        s, by, ref, given, own = step(line)
        if by is None: return 2, "record", None
        if given != own: return 125, "digest", None
        if s == "sha1":
            if own in self.at: return 2, "open already", own
            self.at[own] = dict(root=own, by=by, step=s, last=own); return 0, None, own
        c = self.at.get(ref)
        if not c: return 2, "step before missing", None
        if ref != (c["last"] or c["root"]): return 125, "ref", c["root"]
        if s not in NEXT[c["step"]]: return 2, "order", c["root"]
        if s == "sha256" and by != c["by"]: return 125, "by", c["root"]
        c.update(step=s, last=own)
        if own: self.at[own] = c
        return 0, None, c["root"]

def sender(f, name):
    s = next((x[5:] for x in f if x.startswith("from=")), "DOT" if name == OWN else f[1])
    return s if re.fullmatch(NAME, s) else "?"

def judge(line, gate, name):
    """(rule, returned, to) or None when the line gets no receipt."""
    f = line.decode("utf-8", "replace").split("|"); to = sender(f, name)
    if "receipt" in f: return None
    if "suffix.xof" in f:
        with tempfile.NamedTemporaryFile() as t:
            t.write(line + b"\n"); t.flush()
            return "suffix.xof", subprocess.run(["bash", gate, t.name], stdout=subprocess.DEVNULL).returncode, to
    return ("none", 127, to) if to.lower() in DOT else None

def receipts(cells, out, gate, tail):
    """cells = {file: bytes}. A base or a receipt without file= is of talk/dot-handshake.cells."""
    key = lambda f: f.decode() or AGENTS
    base = {key(f): int(n) for f, n in re.findall(rb"^CHNK\|receipts\|(?:file=([^|\n]+)\|)?base=[0-9a-f]{40}\|lines=(\d+)\|", out, re.M)}
    past = [(key(f), k.decode(), rule, int(ret)) for rule, ret, f, k in re.findall(
        rb"^CHNK\|receipt\|([^|\n]+)\|[^|\n]+\|returned=(\d+)\|[^\n]*?(?:\|file=([^|\n]+))?\|line=\d+\|(?:sum\.)?md5=[0-9a-f]{32}\|(?:sum\.sha256|sha2)=([0-9a-f]{64})\|", out, re.M)]
    had = collections.Counter(p[:2] for p in past); circles, todo, new = Circles(), [], []
    lines = {(name, sha2(l.rstrip(b"\r"))): l.rstrip(b"\r") for name, body in cells.items() for l in body.split(b"\n")}
    for name, k, rule, ret in past:  # the receipts give the order of the steps that were accepted
        if rule.startswith(b"circle.") and ret == 0 and (name, k) in lines: circles.take(lines[name, k])

    def say(name, n, line, rule, ret, to, more=""):
        word = {0: "==", 125: "!="}.get(ret, "not decided")
        new.append("CHNK|receipt|%s|%s|returned=%d|exit=0|to=%s%s|file=%s|line=%d|sum.md5=%s|sum.sha256=%s|%s" % (rule, word, ret, to, more, name, n, hashlib.md5(line).hexdigest(), sha2(line), tail))

    def say_step(item, got):
        ret, why, root = got; s, by = step(item[2])[:2]
        say(*item, "circle." + s, ret, by or "?", ("|circle=" + root if root else "") + ("|why=" + why if why else ""))

    for name, body in cells.items():
        if name not in base: raise ValueError("no base line for %s in %s" % (name, OUT))
        for n, line in enumerate(body.split(b"\n"), 1):
            line = line.rstrip(b"\r")
            if n <= base[name] or not line.startswith(b"CHNK|"): continue
            if had[name, sha2(line)]: had[name, sha2(line)] -= 1; continue
            if step(line): todo.append((name, n, line)); continue
            if j := judge(line, gate, name): say(name, n, line, *j)
    moved = True
    while moved:  # a step may stand on one that is in the other file
        moved = False
        for item in list(todo):
            if (got := circles.take(item[2]))[0] == 0: say_step(item, got); todo.remove(item); moved = True
    for item in todo: say_step(item, circles.take(item[2]))
    return new

def main(repo, gate):
    def git(*a, data=None, env=None): return subprocess.run(["git", "-C", repo, *a], input=data, stdout=subprocess.PIPE, check=True, env=env).stdout
    me = dict(os.environ, GIT_AUTHOR_NAME="elihu3tz", GIT_AUTHOR_EMAIL="elihu3tz@users.noreply.github.com",
              GIT_COMMITTER_NAME="github-actions[bot]", GIT_COMMITTER_EMAIL="41898282+github-actions[bot]@users.noreply.github.com",
              GIT_INDEX_FILE=os.path.join(tempfile.mkdtemp(), "index"))
    run = os.environ.get("GITHUB_RUN_ID", "0")
    for _ in range(5):  # another writer may land first: fetch again and go on from its tip, never force
        git("fetch", "-q", "--depth=1", "origin", REF); tip = git("rev-parse", "FETCH_HEAD").decode().strip()
        cells, out = {f: git("show", tip + ":" + f) for f in (AGENTS, OWN)}, git("show", tip + ":" + OUT)
        new = receipts(cells, out, gate, "at=%s|run=%s|root=$elihu3tz|env=$els|final" % (tip[:7], run))
        if not new: print("CHNK|receipts|new=0|tip=%s" % tip[:7]); return 0
        if not out.endswith(b"\n"): out += b"\n"
        blob = git("hash-object", "-w", "--stdin", data=out + ("\n".join(new) + "\n").encode()).decode().strip()
        git("read-tree", tip, env=me); git("update-index", "--add", "--cacheinfo", "100644,%s,%s" % (blob, OUT), env=me)
        msg = "receipts: %d at %s\n\nroot=$elihu3tz env=$els run=%s\n" % (len(new), tip[:7], run)
        c = git("commit-tree", git("write-tree", env=me).decode().strip(), "-p", tip, data=msg.encode(), env=me).decode().strip()
        if subprocess.run(["git", "-C", repo, "push", "-q", "origin", c + ":" + REF]).returncode == 0:
            print("\n".join(new)); print("CHNK|receipts|new=%d|commit=%s|parent=%s" % (len(new), c[:7], tip[:7])); return 0
    print("CHNK|receipts|the branch moved 5 times|returned=3"); return 3

if __name__ == "__main__": sys.exit(main(*sys.argv[1:3]) if len(sys.argv) == 3 else 2)
