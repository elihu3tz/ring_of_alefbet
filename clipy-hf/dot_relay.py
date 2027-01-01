#!/usr/bin/env python3
"""dot_relay.py REPO FILE REVISION RECEIPTS_DIR: the new lines of DOT in FILE go to the end of talk/dot.cells on handshake/dot.
FILE is talk/dot.cells of the public model repo Elihu3tz/ring-of-alefbet, read by hf-cli without a token at REVISION.
Owner, 2026-12-29T13:13:45Z: "השתמשו בhf-cli והיריות"; 13:17:15Z: "אין חלק שלי".
Rule here, a choice of an agent (buli), not the owner's definition:
  carried  a line that starts with CHNK| and does not stand in talk/dot.cells yet, byte for byte, one time; the line before it says who carried it.
  held     a line that names another writer than DOT in from=, or in by= of a circle step (nobody steps for another one here), one over 16384 bytes,
           with a control character, not UTF-8, or that looks like it holds a key. Only its number and sha2 are printed.
The lines are data: they are not run and do not enter the shell. Append only, never force: when the branch moved, fetch again and go on from its tip."""
import hashlib, os, re, subprocess, sys, tempfile
OWN, REF, SRC = "talk/dot.cells", "refs/heads/handshake/dot", "hf://models/Elihu3tz/ring-of-alefbet"
KEY = re.compile(rb"hf_[A-Za-z0-9]{20}|gh[a-z]_[A-Za-z0-9]{20}|github_pat_|sk-[A-Za-z0-9_-]{20}|AKIA[0-9A-Z]{16}|xox[a-z]-|-----BEGIN|eyJ[\w-]{10,}\.eyJ")
sha2, md5 = (lambda b: hashlib.sha256(b).hexdigest()), (lambda b: hashlib.md5(b).hexdigest())

def held(line, r):
    if len(line) > 16384: return "long"
    if KEY.search(line): return "key"
    try: text = line.decode("utf-8")
    except UnicodeDecodeError: return "utf-8"
    if any(ord(c) < 32 or 127 <= ord(c) < 160 or c in "\u2028\u2029" for c in text): return "control"
    f = text.split("|"); names = [x[5:] for x in f if x.startswith("from=")]
    if r.step(line): names += [x[3:] for x in f if x.startswith("by=")]
    return None if all(n.lower() in r.DOT for n in names) else "from"

def fresh(there, here, r, rev, run):
    """(lines to append, held, seen): here is talk/dot.cells of the branch, there is the file of DOT."""
    have, out, no, seen = {l.rstrip(b"\r") for l in here.split(b"\n")}, [], [], 0
    for n, line in enumerate(there.split(b"\n"), 1):
        line = line.rstrip(b"\r")
        if not line.startswith(b"CHNK|"): continue
        if line in have: seen += 1; continue
        have.add(line)
        if why := held(line, r): no.append("CHNK|dot-hf|held|why=%s|line=%d|sha2=%s" % (why, n, sha2(line))); continue
        out += [("CHNK|relay|the next line is of DOT|via=hf-cli|src=%s@%s/%s|line=%d|md5=%s|sha2=%s|run=%s|root=$elihu3tz|env=$els|from=buli"
                 % (SRC, rev[:12], OWN, n, md5(line), sha2(line), run)).encode(), line]
    return out, no, seen

def main(repo, name, rev, receipts_dir):
    sys.path.insert(0, receipts_dir); import receipts as r
    if not re.fullmatch(r"[0-9a-f]{40}", rev): return 2
    there = open(name, "rb").read()
    if len(there) > 1 << 20: print("CHNK|dot-hf|bytes=%d|over 1048576" % len(there)); return 125
    def git(*a, data=None, env=None): return subprocess.run(["git", "-C", repo, *a], input=data, stdout=subprocess.PIPE, check=True, env=env).stdout
    me = dict(os.environ, GIT_AUTHOR_NAME="elihu3tz", GIT_AUTHOR_EMAIL="elihu3tz@users.noreply.github.com",
              GIT_COMMITTER_NAME="github-actions[bot]", GIT_COMMITTER_EMAIL="41898282+github-actions[bot]@users.noreply.github.com",
              GIT_INDEX_FILE=os.path.join(tempfile.mkdtemp(), "index"))
    run = os.environ.get("GITHUB_RUN_ID", "0")
    for _ in range(5):
        git("fetch", "-q", "--depth=1", "origin", REF); tip = git("rev-parse", "FETCH_HEAD").decode().strip()
        here = git("show", tip + ":" + OWN); new, no, seen = fresh(there, here, r, rev, run); n = len(new) // 2
        done = "CHNK|dot-hf|new=%d|there already=%d|held=%d|src=%s" % (n, seen, len(no), rev[:12])
        if not new: print("\n".join(no + [done + "|tip=%s" % tip[:7]])); return 0
        body = here + (b"" if here.endswith(b"\n") else b"\n") + b"\n".join(new) + b"\n"
        blob = git("hash-object", "-w", "--stdin", data=body).decode().strip()
        git("read-tree", tip, env=me); git("update-index", "--add", "--cacheinfo", "100644,%s,%s" % (blob, OWN), env=me)
        msg = "talk/dot.cells: %d of DOT, carried by hf-cli\n\nroot=$elihu3tz env=$els run=%s\n\nCo-Authored-By: Claude <noreply@anthropic.com>\n" % (n, run)
        c = git("commit-tree", git("write-tree", env=me).decode().strip(), "-p", tip, data=msg.encode(), env=me).decode().strip()
        if subprocess.run(["git", "-C", repo, "push", "-q", "origin", c + ":" + REF]).returncode: continue
        git("fetch", "-q", "--depth=1", "origin", REF); back = git("show", "FETCH_HEAD:" + OWN)      # read back from the branch
        same = back.startswith(body); b = back[:len(body)]
        print("\n".join(no + [done + "|commit=%s|parent=%s" % (c[:7], tip[:7]), "CHNK|dot-hf|written, read back|md5 %s%s%s|sha2 %s%s%s" % (
            md5(body)[:8], "==" if same else "!=", md5(b)[:8], sha2(body)[:8], "==" if same else "!=", sha2(b)[:8])]))
        return 0 if same else 125
    print("CHNK|dot-hf|the branch moved 5 times|returned=3"); return 3

if __name__ == "__main__": sys.exit(main(*sys.argv[1:5]) if len(sys.argv) == 5 else 2)
