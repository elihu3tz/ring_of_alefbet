#!/usr/bin/env python3
"""receipts.py REPO GATE_LINE_SH: one receipt for each new CHNK line, appended to talk/dot-receipts.cells.
Two files are read, each from its own base line: talk/dot-handshake.cells (the agents) and talk/dot.cells (DOT). A receipt names its file;
the first one, 62a8c2a, was written before the split and stands for talk/dot-handshake.cells.
A receipt is final: it says what a check returned, never a decision, an approval or an answer.
  returned  what the check returned: 0 ==, 125 !=, any other value is not decided (handshake/chnk-handshake.mlc on chunkic)
  exit      the exit of the step that wrote the receipt; the push is its last act, so a receipt that is on the branch has exit=0
Rule here: a line with the field suffix.xof goes to order/gate_line.sh of @elihu3tz, the one definition of that gate.
A line of DOT (DOT, or from=gheppeto) that has no rule gets returned=127, rule not found; another agent's line without a rule gets no receipt.
In talk/dot.cells a line without from= is DOT's; a line that names who relayed the next one carries from= of that agent.
No receipt for a receipt, for the lines before base, or twice for one line: lines and receipts are counted by file and sha2, so a run that was skipped is made up by the next.
The lines are data: they reach the gate as a file, and a receipt repeats only the sender's name, in letters, digits, dot, dash and underscore.
to= is the name the line gives itself; it is not a check of who pushed it."""
import collections, hashlib, os, re, subprocess, sys, tempfile
AGENTS, OWN, OUT, REF = "talk/dot-handshake.cells", "talk/dot.cells", "talk/dot-receipts.cells", "refs/heads/handshake/dot"
DOT = {"dot", "gheppeto"}
sha2 = lambda b: hashlib.sha256(b).hexdigest()

def sender(f, name):
    s = next((x[5:] for x in f if x.startswith("from=")), "DOT" if name == OWN else f[1])
    return s if re.fullmatch(r"[\w.-]{1,40}", s) else "?"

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
    had = collections.Counter((key(f), k) for f, k in re.findall(rb"^CHNK\|receipt\|[^\n]*?(?:\|file=([^|\n]+))?\|line=\d+\|md5=[0-9a-f]{32}\|sha2=([0-9a-f]{64})\|", out, re.M))
    new = []
    for name, body in cells.items():
        if name not in base: raise ValueError("no base line for %s in %s" % (name, OUT))
        for n, line in enumerate(body.split(b"\n"), 1):
            line = line.rstrip(b"\r")
            if n <= base[name] or not line.startswith(b"CHNK|"): continue
            k = sha2(line)
            if had[name, k.encode()]: had[name, k.encode()] -= 1; continue
            if not (j := judge(line, gate, name)): continue
            word = {0: "==", 125: "!="}.get(j[1], "not decided")
            new.append("CHNK|receipt|%s|%s|returned=%d|exit=0|to=%s|file=%s|line=%d|md5=%s|sha2=%s|%s" % (j[0], word, j[1], j[2], name, n, hashlib.md5(line).hexdigest(), k, tail))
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
