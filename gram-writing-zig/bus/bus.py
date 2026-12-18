#!/usr/bin/env python3
"""Agent bus on git branch agents/bus. Every write is one commit, made with git plumbing.

  bus.py status [--from L]                     tasks, then fires and who has not echoed yet
  bus.py post  <agent> <kind> <task> [note]    append an event (same event twice is dropped)
  bus.py claim <agent> <task> [note]           exit 0 = yours, 3 = someone else holds it
  bus.py done  <agent> <task> [note]           close a task you hold
  bus.py fire  --from L --to M|* <line...>     a message becomes a FIRE event
  bus.py tick  --from L                        L writes ECHO only for fires addressed to L (or *)
  bus.py relay --peer <remote>                 feedback loop: FIRE/ECHO missing on either bus is copied over
  bus.py wake-plan --before <sha> --after <sha>  letters to wake for the FIRE events new in that push (JSON)
  bus.py wake-plan --pending                   letters that have a FIRE waiting for their echo (JSON)
  bus.py matrix <bits> [<bits> ...]            NAND tree root of each 6- or 7-bit word, T/F/U
  bus.py selftest                              local bare repo only, never pushes to GitHub

Modes (--mode or BUS_MODE):
  file   (default) append one line to events.jsonl; the commit message carries the event too
  empty  the commit has its parent's tree (git commit --allow-empty in plumbing form);
         the event lives only in the commit message line "bus-event: {...}"

Locking: a write counts only once a plain `git push` (never --force) is accepted.
A rejected push means someone wrote first: fetch, re-check, retry.

Identity: FROM/--from is a label. It is not an authenticated Git identity.
Author is elihu3tz (BUS_AUTHOR_NAME / BUS_AUTHOR_EMAIL); committer is "bus/<from>".
"""
import hashlib, json, os, random, re, subprocess, sys, time

LOG = "events.jsonl"
BRANCH = os.environ.get("BUS_BRANCH", "agents/bus")
REMOTE = os.environ.get("BUS_REMOTE", "origin")
TAG = "bus-event: "
LETTERS = "אבגדהוזחטיכלמנסעפצקרשת"
AUTHOR = (os.environ.get("BUS_AUTHOR_NAME", "elihu3tz"),
          os.environ.get("BUS_AUTHOR_EMAIL", "elihu3tz@users.noreply.github.com"))


def git(*a, check=True, input=None, env=None):
    r = subprocess.run(["git", *a], capture_output=True, text=True, input=input,
                       env={**os.environ, **(env or {})})
    if check and r.returncode:
        raise RuntimeError(f"git {' '.join(a)}: {r.stderr.strip()}")
    return r


# ---------- NAND matrix (6 or 7 bits per word) ----------
def nand(a, b):
    return 0 if (a and b) else 1


def tree(bits):
    """Pairwise NAND, level by level; an odd last bit is carried up unchanged."""
    level = list(bits)
    while len(level) > 1:
        nxt = [nand(level[i], level[i + 1]) for i in range(0, len(level) - 1, 2)]
        if len(level) % 2:
            nxt.append(level[-1])
        level = nxt
    return level[0]


def matrix_word(w):
    if not re.fullmatch(r"[01]{6,7}", w):
        return "U"
    return "T" if tree(int(c) for c in w) else "F"


def matrix(text):
    """Words of 6 or 7 bits. A 21-bit run with no spaces is read as three 7-bit words."""
    words = []
    for w in text.split():
        if re.fullmatch(r"[01]{21}", w):
            words += [w[0:7], w[7:14], w[14:21]]
        else:
            words.append(w)
    return [(w, matrix_word(w)) for w in words]


# ---------- read ----------
def track(remote):
    return f"refs/remotes/{remote}/{BRANCH}"


def fetch(remote=None):
    remote = remote or REMOTE
    git("fetch", "-q", remote, f"+refs/heads/{BRANCH}:{track(remote)}")
    return git("rev-parse", track(remote)).stdout.strip()


def file_events(commit):
    r = git("show", f"{commit}:{LOG}", check=False)
    return r.stdout if r.returncode == 0 else ""


def read(commit):
    evs, seen = [], set()
    for l in file_events(commit).splitlines():
        if l.strip():
            e = json.loads(l)
            evs.append(e); seen.add(e["id"])
    out = git("log", "--first-parent", "--reverse", "--format=%B%x1e", commit).stdout
    for msg in out.split("\x1e"):
        for l in msg.splitlines():
            if l.startswith(TAG):
                e = json.loads(l[len(TAG):])
                if e["id"] not in seen:
                    evs.append(e); seen.add(e["id"])
    return evs


# ---------- write ----------
def event(agent, kind, task, note, **extra):
    body = {"agent": agent, "kind": kind, "task": task, "note": note}
    eid = hashlib.sha256(json.dumps(body, sort_keys=True, ensure_ascii=False).encode()).hexdigest()[:16]
    return {"id": eid, "ts": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), **body, **extra}


def make_commit(base, ev, mode):
    line = json.dumps(ev, ensure_ascii=False)
    if mode == "empty":
        tree_id = git("rev-parse", f"{base}^{{tree}}").stdout.strip()
    else:
        old = file_events(base)
        if old and not old.endswith("\n"):
            old += "\n"
        blob = git("hash-object", "-w", "--stdin", input=old + line + "\n").stdout.strip()
        rows = [r for r in git("ls-tree", base).stdout.splitlines() if r.split("\t", 1)[1] != LOG]
        rows.append(f"100644 blob {blob}\t{LOG}")
        tree_id = git("mktree", input="\n".join(rows) + "\n").stdout.strip()
    msg = f"bus: {ev['agent']} {ev['kind']} {ev['task']}\n\n{TAG}{line}\n"
    env = {"GIT_AUTHOR_NAME": AUTHOR[0], "GIT_AUTHOR_EMAIL": AUTHOR[1],
           "GIT_COMMITTER_NAME": "bus/relay" if "via" in ev else f"bus/{ev['agent']}",
           "GIT_COMMITTER_EMAIL": AUTHOR[1]}
    return git("commit-tree", tree_id, "-p", base, input=msg, env=env).stdout.strip()


def append(ev_fn, mode, guard=None, tries=int(os.environ.get("BUS_TRIES", "25")), remote=None):
    """ev_fn(events) -> event, or None when there is nothing to write."""
    remote = remote or REMOTE
    for n in range(tries):
        base = fetch(remote)
        evs = read(base)
        ev = ev_fn(evs)
        if ev is None:
            return "nothing"
        if any(e["id"] == ev["id"] for e in evs):
            return "duplicate"
        if guard and (why := guard(evs)):
            return why
        c = make_commit(base, ev, mode)
        if git("push", "-q", remote, f"{c}:refs/heads/{BRANCH}", check=False).returncode == 0:
            git("update-ref", track(remote), c)
            return "ok"
        time.sleep(random.uniform(0.2, 1.0) * min(n + 1, 5))
    return "gave-up"


# ---------- bus logic ----------
def holder(events, task):
    h = None
    for e in events:
        if e["task"] != task:
            continue
        if e["kind"] == "claim" and h is None:
            h = e["agent"]
        elif e["kind"] in ("done", "release") and e["agent"] == h:
            h = "#done" if e["kind"] == "done" else None
    return h


def pending(events, letter):
    """Fires addressed to letter (or *), not sent by it, with no echo from it yet."""
    echoed = {e["task"] for e in events if e["kind"] == "echo" and e["agent"] == letter}
    return [e for e in events if e["kind"] == "fire" and e["task"] in (letter, "*")
            and e["agent"] != letter and e["id"] not in echoed]


def echo_for(fire, letter):
    roots = "".join(r for _, r in matrix(fire["note"])) or "U"
    return event(letter, "echo", fire["id"],
                 f"echo={fire['task']}|from={letter}|to={fire['agent']}|root={roots}")


RELAY_KINDS = ("fire", "echo")


def relay(peer, mode):
    """Feedback loop between two buses: copy every FIRE/ECHO the other side lacks, both ways.
    The event id is kept, so a copied event is a duplicate on its way back and the loop stops."""
    moved = {}
    for src, dst in ((REMOTE, peer), (peer, REMOTE)):
        have = {e["id"] for e in read(fetch(dst))}
        todo = [e for e in read(fetch(src)) if e["kind"] in RELAY_KINDS and e["id"] not in have]
        n = 0
        for e in todo:
            ev = {**e, "via": e.get("via", src)}
            if append(lambda evs, ev=ev: ev, mode, remote=dst) == "ok":
                n += 1
        moved[f"{src}->{dst}"] = n
    return moved


# ---------- wake by logic, not by time ----------
ZERO = "0" * 40


def who_wakes(fire):
    """THE one rule for which letters a FIRE wakes. Default: its addressee ('*' = every letter
    but the sender). Status F: this rule is the agent's default until Elihu defines it
    (later it may come from the handshake channel). Change only this function."""
    if fire["task"] == "*":
        return [L for L in LETTERS if L != fire["agent"]]
    return [fire["task"]] if fire["task"] in LETTERS else []


def new_events(before, after):
    old = set() if not before or before == ZERO else {e["id"] for e in read(before)}
    return [e for e in read(after) if e["id"] not in old]


def wake_plan(events):
    """Only FIRE wakes. A push that adds only ECHO (what a wake itself writes) wakes nobody,
    so a wake can never trigger another wake."""
    out = []
    for e in events:
        if e["kind"] == "fire":
            for L in who_wakes(e):
                if L not in out:
                    out.append(L)
    return out


def opt(argv, name, default=None):
    if name in argv:
        i = argv.index(name)
        v = argv[i + 1]
        del argv[i:i + 2]
        return v
    return default


def main(argv):
    argv = list(argv)
    mode = opt(argv, "--mode", os.environ.get("BUS_MODE", "file"))
    if mode not in ("file", "empty"):
        print("mode must be file or empty"); return 2
    if not argv or argv[0] == "status":
        who = opt(argv, "--from")
        evs = read(fetch())
        for t in dict.fromkeys(e["task"] for e in evs if e["kind"] not in ("fire", "echo")):
            last = [e for e in evs if e["task"] == t][-1]
            print(f"{t:28} holder={holder(evs, t) or '-':12} last={last['kind']}:{last['agent']} {last['note']}")
        for L in ([who] if who else LETTERS):
            p = pending(evs, L)
            if p or who:
                print(f"PENDING {L} {len(p)} " + " ".join(e["id"] for e in p))
        return 0
    cmd = argv.pop(0)
    if cmd == "matrix":
        for w, r in matrix(" ".join(argv)):
            print(f"{w} root={r}")
        return 0
    if cmd == "selftest":
        return selftest()
    if cmd == "wake-plan":
        if "--pending" in argv:
            evs = read(fetch())
            letters = [L for L in LETTERS if pending(evs, L)]
        else:
            before, after = opt(argv, "--before"), opt(argv, "--after")
            if not after:
                print("wake-plan needs --after <sha> (and --before <sha>) or --pending"); return 2
            letters = wake_plan(new_events(before, after))
        print(json.dumps(letters, ensure_ascii=False))
        return 0
    if cmd == "relay":
        peer = opt(argv, "--peer")
        if not peer:
            print("relay needs --peer <git remote name>"); return 2
        moved = relay(peer, mode)
        print(" ".join(f"{k}={v}" for k, v in moved.items()))
        return 0
    if cmd == "fire":
        frm, to = opt(argv, "--from"), opt(argv, "--to", "*")
        line = " ".join(argv).strip()
        if not frm:
            print("fire needs --from"); return 2
        if not line:
            print("SKIPPED"); return 0
        r = append(lambda evs: event(frm, "fire", to, line), mode)
    elif cmd == "tick":
        frm = opt(argv, "--from")
        if not frm:
            print("tick needs --from: a letter answers only for itself"); return 2
        wrote = 0
        while True:
            r = append(lambda evs: (lambda p: echo_for(p[0], frm) if p else None)(pending(evs, frm)), mode)
            if r != "ok":
                break
            wrote += 1
        print(f"echo from={frm} wrote={wrote}")
        r = "ok" if r == "nothing" else r
    elif cmd == "post":
        agent, kind, task, *note = argv
        if kind in ("claim", "done", "release", "fire", "echo"):
            print(f"refused: use 'bus.py {kind}', not post"); return 2
        r = append(lambda evs: event(agent, kind, task, " ".join(note)), mode)
    elif cmd in ("claim", "done", "release"):
        agent, task, *note = argv

        def guard(evs):
            h = holder(evs, task)
            if cmd == "claim" and h not in (None, agent):
                return "held-by:" + h
            if cmd != "claim" and h != agent:
                return "not-yours:" + str(h)
        r = append(lambda evs: event(agent, cmd, task, " ".join(note)), mode, guard)
    else:
        print(__doc__); return 2
    print(r)
    return 0 if r in ("ok", "duplicate") else 3


# ---------- selftest: local bare repo only ----------
def selftest():
    import tempfile, threading
    ref_root = lambda bs: bs[0] if len(bs) == 1 else ref_root(
        [nand(bs[i], bs[i + 1]) for i in range(0, len(bs) - 1, 2)] + (bs[-1:] if len(bs) % 2 else []))
    res = {}
    for n in (6, 7):
        ok = sum(matrix_word(format(v, f"0{n}b")) == ("T" if ref_root([int(c) for c in format(v, f"0{n}b")]) else "F")
                 for v in range(2 ** n))
        res[f"NAND_MATRIX{n}"] = f"{ok}/{2 ** n}"
    res["DEFAULT_111100_ROOT"] = matrix_word("111100")
    res["ROOT_1101100"] = matrix_word("1101100")
    res["ROOT_21BIT"] = "".join(r for _, r in matrix("110000110110110000111"))
    res["ROOT_8BIT"] = matrix_word("11011001")

    tmp = tempfile.mkdtemp(prefix="bus-selftest-")
    bare, a, b = (os.path.join(tmp, x) for x in ("remote.git", "a", "b"))
    run = lambda *c, cwd=tmp: subprocess.run(c, cwd=cwd, capture_output=True, text=True, check=True)
    run("git", "init", "-q", "--bare", bare)
    run("git", "clone", "-q", bare, a)
    seed = '{"id": "0000000000000001", "ts": "2026-12-15T00:00:00Z", "agent": "x", "kind": "open", "task": "t0", "note": "legacy"}\n'
    with open(os.path.join(a, LOG), "w", encoding="utf-8") as f:
        f.write(seed)
    for c in (["git", "checkout", "-q", "-b", BRANCH], ["git", "add", LOG],
              ["git", "-c", "user.name=seed", "-c", "user.email=s@x", "commit", "-q", "-m", "seed"],
              ["git", "push", "-q", "origin", BRANCH]):
        run(*c, cwd=a)
    run("git", "clone", "-q", "-b", BRANCH, bare, b)

    def call(repo, *args):
        r = subprocess.run([sys.executable, "-I", os.path.abspath(__file__), *args],
                           cwd=repo, capture_output=True, text=True)
        return r.returncode, r.stdout.strip()

    rc, out = call(a, "fire", "--from", "ל", "--to", "*", "1101100", "1011011", "0000111")
    res["NEW_FIRE"] = "T" if (rc, out) == (0, "ok") else "F"
    rc, out = call(a, "fire", "--from", "ל", "--to", "*", "1101100", "1011011", "0000111")
    res["DUP_FIRE"] = out
    res["EMPTY_LINE"] = call(a, "fire", "--from", "ל", "--to", "א", "   ")[1]
    call(a, "fire", "--from", "ב", "--to", "א", "111100")
    old_os = os.getcwd(); os.chdir(a)
    head = fetch(); content = file_events(head); evs = read(head)
    os.chdir(old_os)
    res["CANONICAL_PREFIX"] = "T" if content.startswith(seed) else "F"

    # two letters tick at the same time from two clones
    outs = {}
    th = [threading.Thread(target=lambda r, L: outs.__setitem__(L, call(r, "tick", "--from", L)), args=x)
          for x in ((a, "א"), (b, "ב"))]
    [t.start() for t in th]; [t.join() for t in th]
    os.chdir(a); evs = read(fetch()); os.chdir(old_os)
    echoes = [e for e in evs if e["kind"] == "echo"]
    res["ECHO_RACE"] = "T" if sorted(e["agent"] for e in echoes) == ["א", "א", "ב"] else "F"
    res["ECHO_OWN"] = "T" if all(e["agent"] in ("א", "ב") for e in echoes) and \
        not [e for e in pending(evs, "א")] and len(pending(evs, "ג")) == 1 else "F"
    ids = [e["id"] for e in evs]
    res["DUPLICATES"] = len(ids) - len(set(ids))
    res["NO_FROM_TICK"] = "refused" if call(a, "tick")[0] == 2 else "F"

    # empty-commit mode: tree unchanged, event only in the message
    rc, out = call(b, "--mode", "empty", "fire", "--from", "ג", "--to", "ד", "1111110")
    os.chdir(b); head = fetch()
    same_tree = git("rev-parse", f"{head}^{{tree}}").stdout == git("rev-parse", f"{head}~1^{{tree}}").stdout
    in_log = any(e["kind"] == "fire" and e["agent"] == "ג" for e in read(head))
    author = git("log", "-1", "--format=%an|%cn", head).stdout.strip()
    os.chdir(old_os)
    res["EMPTY_COMMIT"] = "T" if out == "ok" and same_tree and in_log else "F"
    res["AUTHOR"] = author

    # claim lock from the original bus.py still holds
    r1 = call(a, "claim", "codex", "deploy", "x")[0]
    r2 = call(b, "claim", "claude", "deploy", "y")[0]
    res["CLAIM_LOCK"] = "T" if (r1, r2) == (0, 3) else "F"
    # wake by logic: plan for a push = letters addressed by its new FIRE events; ECHO-only push wakes nobody
    os.chdir(a); h0 = fetch(); os.chdir(old_os)
    call(a, "fire", "--from", "ה", "--to", "ז", "1100001")
    os.chdir(a); h1 = fetch(); os.chdir(old_os)
    plan = json.loads(call(a, "wake-plan", "--before", h0, "--after", h1)[1])
    res["WAKE_ADDRESSEE"] = "T" if plan == ["ז"] else f"F{plan}"
    call(a, "tick", "--from", "ז")
    os.chdir(a); h2 = fetch(); os.chdir(old_os)
    plan2 = json.loads(call(a, "wake-plan", "--before", h1, "--after", h2)[1])
    res["WAKE_LOOP_GUARD"] = "T" if plan2 == [] else f"F{plan2}"
    pend = json.loads(call(a, "wake-plan", "--pending")[1])
    res["WAKE_PENDING_ONLY"] = "T" if "ז" not in pend and "ג" in pend else f"F{pend}"
    call(a, "fire", "--from", "ל", "--to", "*", "0011001")
    os.chdir(a); h3 = fetch(); os.chdir(old_os)
    plan3 = json.loads(call(a, "wake-plan", "--before", h2, "--after", h3)[1])
    res["WAKE_STAR"] = "T" if len(plan3) == 21 and "ל" not in plan3 else f"F{len(plan3)}"
    call(b, "--mode", "empty", "fire", "--from", "ח", "--to", "ט", "1010101")
    os.chdir(a); h4 = fetch(); os.chdir(old_os)
    plan4 = json.loads(call(a, "wake-plan", "--before", h3, "--after", h4)[1])
    res["WAKE_EMPTY_COMMIT"] = "T" if plan4 == ["ט"] else f"F{plan4}"
    res["LIVE_PUSH"] = "NOT_RUN"
    res["TMP"] = tmp
    print("; ".join(f"{k}={v}" for k, v in res.items()))
    good = (res["NAND_MATRIX6"] == "64/64" and res["NAND_MATRIX7"] == "128/128"
            and res["DEFAULT_111100_ROOT"] == "F" and res["ROOT_1101100"] != "U"
            and res["DUP_FIRE"] == "duplicate" and res["EMPTY_LINE"] == "SKIPPED"
            and res["DUPLICATES"] == 0 and all(res[k] == "T" for k in
            ("NEW_FIRE", "CANONICAL_PREFIX", "ECHO_RACE", "ECHO_OWN", "EMPTY_COMMIT", "CLAIM_LOCK",
             "WAKE_ADDRESSEE", "WAKE_LOOP_GUARD", "WAKE_STAR", "WAKE_EMPTY_COMMIT", "WAKE_PENDING_ONLY")))
    return 0 if good else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
