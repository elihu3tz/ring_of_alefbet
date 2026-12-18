#!/usr/bin/env python3
# GRAM / SCH-K3 / GIT FIRE.CELLS ECHO over EMPTY COMMITS / IDENT=8
# Each event is one commit whose tree is git's empty tree; the event is the
# commit message (canonical JSON). The branch is the log: append only, no
# force, parents chain the order. Nothing in any working tree changes.
#
# Rules kept from gram-fire-cells-echo:
#   - FIRE and ECHO are immutable events; a later FIRE on a row replaces it.
#   - an ECHO counts only if bits/fire match the FIRE it answers.
# Rules added:
#   - every FIRE names its addressee (--to); `tick --from X` answers only
#     FIREs addressed to X, so no letter echoes on another's behalf.
#   - matrix() takes 2..63 bits (7-bit ring ids and 21-bit subjects too);
#     anything else is U, never F.
#   - `wake` lists who has pending FIREs; it writes nothing.
import argparse, concurrent.futures, datetime, hashlib, json, os, re
import subprocess, tempfile, time
from pathlib import Path

REF = "refs/heads/agents/bus"
PROTO = "gram-fire-echo/v2"
EMPTY_TREE = "4b825dc642cb6eb9a060e54bf8d69288fbee4904"
LETTERS = "א ב ג ד ה ו ז ח ט י כ ל מ נ ס ע פ צ ק ר ש ת".split()
STACK = ["environment", "inode", "not-inode", "helper", "main"]
NODES = LETTERS + STACK
FIRST, LAST = 2, 2 + len(NODES) - 1   # one row per node: letters, then the stack


def route_ok(src, dst):
    # gram routing: reaching a stack role, or speaking as one, goes through
    # helper. main is also the ring's root rail, so main -> letter stays direct.
    if dst in STACK or (src in STACK and src != "main"):
        return "helper" in (src, dst) and src != dst
    return True
NAME = re.compile(r"[\w.\-א-ת]{1,32}")


def canon(v):
    return json.dumps(v, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False)


def git(path, *args, data=None, check=True):
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0")
    r = subprocess.run(["git", *args], cwd=path, input=data,
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env)
    if check and r.returncode:
        raise RuntimeError("git %s failed: %s" % (args[0], r.stderr.decode()[-300:]))
    return r


def valid_remote(remote):
    if re.fullmatch(r"https://github\.com/[\w.-]+/[\w.-]+", remote):
        return
    if re.fullmatch(r"git@github\.com:[\w.-]+/[\w.-]+", remote):
        return
    if os.path.isabs(remote) and Path(remote).is_dir():
        return
    raise ValueError("use a GitHub repository or an absolute fixture path")


def utc():
    return datetime.datetime.now(datetime.timezone.utc).isoformat()


def nand(a, b):
    return 1 - (a & b)


def matrix(bits):
    # NODE.NAND: fold NAND / self-NAND over i0..i(n-1), then 14 self-NANDs
    # (n10..n23). For 6 bits this is exactly the original matrix().
    if not isinstance(bits, str) or not re.fullmatch(r"[01]{2,63}", bits):
        return {"root": "U", "outputs": "U", "width": 0}
    ins = [int(v) for v in bits]
    n = nand(nand(ins[0], ins[1]), nand(ins[0], ins[1]))
    for v in ins[2:]:
        x = nand(n, v)
        n = nand(x, x)
    root, out = n, [n]
    for _ in range(10, 24):
        n = nand(n, n)
        out.append(n)
    return {"root": "T" if root else "F", "outputs": "".join(map(str, out)),
            "width": len(ins)}


# ---- the log: commits on REF, oldest first --------------------------------

def snap(work, remote):
    r = git(work, "fetch", "--no-tags", "--", remote, "+%s:%s" % (REF, REF),
            check=False)
    if r.returncode:
        if b"couldn't find remote ref" in r.stderr:
            return None, []           # the bus doesn't exist yet
        raise RuntimeError("fetch failed: " + r.stderr.decode()[-300:])
    tip = git(work, "rev-parse", REF).stdout.decode().strip()
    raw = git(work, "log", "--reverse", "--format=%H%x00%T%x00%B%x1e",
              REF).stdout.decode("utf-8")
    events = []
    for rec in raw.split("\x1e"):
        rec = rec.strip("\n")
        if not rec:
            continue
        oid, tree, msg = rec.split("\x00", 2)
        try:
            e = json.loads(msg.strip())
        except ValueError:
            continue                  # foreign commit: kept, ignored
        if tree != EMPTY_TREE or not isinstance(e, dict):
            continue
        e["_commit"] = oid
        events.append(e)
    return tip, events


def project(events):
    fires, echoes = {}, {}
    for e in events:
        if e.get("proto") != PROTO:
            continue
        if e.get("type") == "FIRE":
            fires[e["row"]] = e
        elif e.get("type") == "ECHO":
            f = fires.get(e.get("row"))
            if not f or f["id"] != e.get("fire_id"):
                continue
            if e.get("bits") != f["bits"] or e.get("fire") != f["fire"]:
                continue
            if e.get("from") != f["to"]:
                continue              # only the addressee may answer
            echoes.setdefault(f["id"], e)
    return fires, echoes


def pending(fires, echoes, who=None):
    return [f for _, f in sorted(fires.items())
            if f["fire"].strip() and f["line"].strip()
            and f["id"] not in echoes and (who is None or f["to"] == who)]


def event(body):
    body = dict(proto=PROTO, **body)
    body["id"] = hashlib.sha256(canon(body).encode()).hexdigest()[:16]
    body["utc"] = utc()
    return body


def append(work, remote, tip, batch):
    parent = tip
    for ev in batch:
        args = ["commit-tree", EMPTY_TREE, "-m", canon(ev)]
        if parent:
            args[2:2] = ["-p", parent]
        parent = git(work, *args).stdout.decode().strip()
    r = git(work, "push", "--", remote, "%s:%s" % (parent, REF), check=False)
    return r.returncode == 0, r.stderr.decode()


def transact(remote, action, actor=None, to=None, fire=None, bits=None,
             line=None, reply=None, sessions=None):
    valid_remote(remote)
    with tempfile.TemporaryDirectory(prefix="gitbus-") as work:
        git(work, "init", "--bare", "-q")
        for _ in range(16):
            tip, events = snap(work, remote)
            fires, echoes = project(events)
            if action == "status":
                return {"rows": [{"row": r, "to": f["to"], "fire": f["fire"],
                                  "bits": f["bits"], "line": f["line"],
                                  "reply": echoes[f["id"]].get("reply", "")
                                  if f["id"] in echoes else "",
                                  "echo": echoes[f["id"]]["echo"]
                                  if f["id"] in echoes else ""}
                                 for r, f in sorted(fires.items())],
                        "pending": len(pending(fires, echoes)),
                        "live_identity": "U"}
            if action == "wake":
                who = {}
                for f in pending(fires, echoes):
                    who.setdefault(f["to"], []).append(f["row"])
                return {"wake": who, "writes": 0}
            if action == "deliver":
                # one message per pending FIRE, for the addressee's own Claude
                # session; prints only, sends nothing
                smap = json.loads(Path(sessions).read_text(encoding="utf-8"))
                out = []
                for f in pending(fires, echoes):
                    sid = smap.get(f["to"], "U")
                    out.append({"to": f["to"], "session": sid,
                                "fire_id": f["id"], "message": (
                        "CHNK|bus|%s|fire|%s|U|from=%s bits=%s line=%s | answer in "
                        "your own words: python3 tools/gitbus.py reply --remote %s "
                        "--from %s --fire-id %s --reply \"…\""
                        % (f["to"], f["fire"], f["from"], f["bits"], f["line"],
                           remote, f["to"], f["id"]))})
                return {"deliver": out, "writes": 0,
                        "unmapped": sorted({o["to"] for o in out if o["session"] == "U"})}
            if action == "reply":
                f = next((x for x in fires.values() if x["id"] == fire), None)
                if not f:
                    raise ValueError("no such FIRE")
                if f["to"] != actor:
                    raise PermissionError("only the addressee may answer")
                if f["id"] in echoes:
                    return {"result": "ALREADY_ANSWERED", "wrote": 0}
                if not (reply or "").strip():
                    return {"result": "NO_REPLY", "wrote": 0}   # no text => no ECHO
                now = utc()
                batch = [event(dict(type="ECHO", row=f["row"], fire_id=f["id"],
                                    fire=f["fire"], bits=f["bits"], **{"from": actor},
                                    reply=reply.strip(),
                                    echo="echo: echo=%s|from=%s|bits=%s|utc=%s"
                                         % (f["fire"], actor, f["bits"], now),
                                    nand=matrix(f["bits"])))]
            elif action == "fire":
                if to not in NODES:
                    raise ValueError("--to must be a ring letter or a stack role")
                if not route_ok(actor, to):
                    raise PermissionError("stack is reached only through helper")
                row = FIRST + NODES.index(to)
                ev = event(dict(type="FIRE", row=row, to=to, **{"from": actor},
                                fire=fire.strip(), bits=bits, line=line.strip()))
                batch = [ev]
            elif action == "tick":
                batch = []
                for f in pending(fires, echoes, actor):
                    now = utc()
                    batch.append(event(dict(
                        type="ECHO", row=f["row"], fire_id=f["id"],
                        fire=f["fire"], bits=f["bits"], **{"from": actor},
                        echo="echo: echo=%s|from=%s|bits=%s|utc=%s"
                             % (f["fire"], actor, f["bits"], now),
                        nand=matrix(f["bits"]))))
                if not batch:
                    return {"result": "NO_PENDING", "wrote": 0}
            else:
                raise ValueError("invalid action")
            ok, err = append(work, remote, tip, batch)
            if ok:
                return {"result": "APPENDED", "wrote": len(batch)}
            if "403" in err:
                raise PermissionError("push refused (403): " + err[-200:])
            time.sleep(0.05)          # someone appended first: re-read
    raise RuntimeError("push not verified; run status before retrying")


# ---- selftest: local bare fixture only, never a real remote ---------------

def _orig_matrix(bits):  # the uploaded 6-bit matrix(), for equivalence
    ins = [int(v) for v in bits]
    n = nand(ins[0], ins[1]); n = nand(n, n)
    for v in ins[2:]:
        n = nand(n, v); n = nand(n, n)
    out = [n]
    for _ in range(10, 24):
        n = nand(n, n); out.append(n)
    return "".join(map(str, out))


def selftest():
    for role in ("AUTHOR", "COMMITTER"):
        os.environ["GIT_%s_NAME" % role] = "gitbus-fixture"
        os.environ["GIT_%s_EMAIL" % role] = "fixture@example.invalid"
    from itertools import product
    for b in product("01", repeat=6):
        s = "".join(b)
        assert matrix(s)["outputs"] == _orig_matrix(s)
    assert matrix("1111011")["width"] == 7 and matrix("1111011")["root"] == "F"
    assert matrix("1111111")["root"] == "T"
    assert matrix("1" * 21)["width"] == 21
    for bad in ("U", "1", "12", "", None, "1" * 64):
        assert matrix(bad)["root"] == "U"
    with tempfile.TemporaryDirectory(prefix="gitbus-test-") as tmp:
        remote = str(Path(tmp) / "remote.git")
        git(tmp, "init", "--bare", "-q", remote)
        assert transact(remote, "status")["rows"] == []      # empty bus
        assert transact(remote, "fire", "main", "ל", "f1", "1111011", "hello")["wrote"] == 1
        assert transact(remote, "fire", "main", "ש", "f2", "1100000", "line")["wrote"] == 1
        assert transact(remote, "fire", "main", "ת", "f3", "1010101", "")["wrote"] == 1
        assert transact(remote, "wake") == {"wake": {"ל": [13], "ש": [22]}, "writes": 0}
        assert transact(remote, "tick", "מ")["wrote"] == 0   # not addressed to מ
        with concurrent.futures.ThreadPoolExecutor(2) as pool:
            res = list(pool.map(lambda a: transact(remote, "tick", a), ["ל", "ש"]))
        assert sum(r["wrote"] for r in res) == 2             # both land, no overwrite
        assert transact(remote, "tick", "ל")["wrote"] == 0   # no duplicates
        st = transact(remote, "status")
        assert [bool(r["echo"]) for r in st["rows"]] == [True, True, False]
        with tempfile.TemporaryDirectory() as chk:
            git(chk, "init", "--bare", "-q")
            git(chk, "fetch", "-q", remote, "%s:%s" % (REF, REF))
            trees = set(git(chk, "log", "--format=%T", REF).stdout.decode().split())
            n = int(git(chk, "rev-list", "--count", REF).stdout)
        assert trees == {EMPTY_TREE} and n == 5
        smap = Path(tmp) / "s.json"
        smap.write_text(json.dumps({"ת": "session_X", "ל": "U"}), encoding="utf-8")
        transact(remote, "fire", "main", "ת", "f4", "1111011", "to tav")
        d = transact(remote, "deliver", sessions=str(smap))
        assert d["writes"] == 0 and [o["to"] for o in d["deliver"]] == ["ת"]
        assert d["deliver"][0]["session"] == "session_X"
        fid = d["deliver"][0]["fire_id"]
        try:
            transact(remote, "reply", "ש", fire=fid, reply="not mine")
            raise AssertionError("non-addressee reply accepted")
        except PermissionError:
            pass
        assert transact(remote, "reply", "ת", fire=fid, reply="")["result"] == "NO_REPLY"
        assert transact(remote, "reply", "ת", fire=fid, reply="tav's own words")["wrote"] == 1
        assert transact(remote, "reply", "ת", fire=fid, reply="again")["wrote"] == 0
        assert [r["reply"] for r in transact(remote, "status")["rows"] if r["to"] == "ת"] == ["tav's own words"]
        assert transact(remote, "fire", "ל", "helper", "s1", "1100000", "to the stack")["wrote"] == 1
        try:
            transact(remote, "fire", "ל", "inode", "s2", "1100000", "skip helper")
            raise AssertionError("letter reached the stack directly")
        except PermissionError:
            pass
        assert transact(remote, "fire", "helper", "inode", "s3", "1100000", "relay")["wrote"] == 1
        print("STACK_VIA_HELPER=T; DIRECT_TO_STACK=REFUSED")
        print("DELIVER=T (writes 0); REPLY_ADDRESSEE_ONLY=T; NO_TEXT_NO_ECHO=T")
        print("NAND_MATRIX=64/64 (same as uploaded); WIDTH=2..63; BAD_INPUT=U")
        print("EMPTY_COMMITS=T (all %d commits, tree %s)" % (n, EMPTY_TREE[:7]))
        print("ADDRESSEE_ONLY=T; ECHO_RACE=T; DUPLICATES=0; EMPTY_LINE=SKIPPED")
        print("WAKE_LIST=T (writes 0); LIVE_PUSH=NOT_RUN")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("action", choices=["fire", "reply", "tick", "status", "wake", "deliver", "selftest"])
    p.add_argument("--remote")
    p.add_argument("--from", dest="actor")
    p.add_argument("--to")
    p.add_argument("--fire")
    p.add_argument("--bits")
    p.add_argument("--line")
    p.add_argument("--fire-id")
    p.add_argument("--reply")
    p.add_argument("--sessions", default=str(Path(__file__).with_name("sessions.json")))
    a = p.parse_args()
    if a.action == "selftest":
        return selftest()
    if not a.remote:
        p.error("--remote required")
    if a.action in ("fire", "tick", "reply") and not (a.actor and NAME.fullmatch(a.actor)):
        p.error("--from <your own name> required")
    if a.action == "fire" and None in (a.to, a.fire, a.bits, a.line):
        p.error("fire requires --to --fire --bits --line")
    if a.action == "reply" and not (a.fire_id and a.reply):
        p.error("reply requires --fire-id and --reply")
    r = transact(a.remote, a.action, a.actor, a.to,
                 a.fire_id if a.action == "reply" else a.fire, a.bits, a.line,
                 a.reply, a.sessions)
    print(json.dumps(r, ensure_ascii=False, sort_keys=True))
    if a.action == "tick":
        print("CHNK|git|wake|echo|%s|%s|wrote=%d"
              % (a.actor, "T" if r["wrote"] else "U", r["wrote"]))


if __name__ == "__main__":
    main()
