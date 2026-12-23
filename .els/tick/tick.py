#!/usr/bin/env python3
"""Tick engine: watches SOURCE.file on origin/state for a new clock line, per tick.yml.

Usage: tick.py [--once] [--repo PATH]
  --once  check one time, without waiting (exit 0 = new tick, 1 = none, 2 = fetch failed)
"""
import argparse, datetime, os, subprocess, sys, time
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
SPEC = os.path.join(HERE, "tick.yml")
STATE = os.path.join(HERE, "state.yml")


def git(repo, *args, check=True):
    r = subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True)
    if check and r.returncode:
        raise RuntimeError(r.stderr.strip())
    return r.stdout


def now():
    return datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def check(repo, src, last):
    ref = f"{src['remote']}/{src['branch']}"
    try:
        git(repo, "fetch", "-q", src["remote"], f"+refs/heads/{src['branch']}:refs/remotes/{ref}")
    except RuntimeError as e:
        return "U", {"error": str(e)}
    lines = [l for l in git(repo, "show", f"{ref}:{src['file']}").splitlines() if src["match"] in l]
    if not lines:
        return "F", None
    line = lines[-1]
    stamp = line.rsplit(src["stamp"], 1)[-1]
    if not stamp > last:
        return "F", None
    changes = [l for l in git(repo, "diff", f"{ref}~1", ref).splitlines()
               if l[:1] in "+-" and l[1:2] not in "+-"]
    return "T", {
        "line": line,
        "stamp": stamp,
        "commit": git(repo, "log", "-1", "--format=%h %an %ad | %s", "--date=iso-strict", ref).strip(),
        "stat": git(repo, "show", "--stat", "--format=", ref).strip().splitlines()[-3:],
        "changes": changes,
    }


def sha256(path):
    import hashlib
    return hashlib.sha256(open(path, "rb").read()).hexdigest()


def tree(root):
    out = {}
    for d, _, fs in os.walk(root):
        for f in fs:
            p = os.path.join(d, f)
            out[os.path.relpath(p, root)] = p
    return out


def dir_tick(spec, left, right):
    """DIRS trigger: tick = T when the two folders differ. Never runs files from them."""
    a, b = tree(left), tree(right)
    only_l, only_r = sorted(set(a) - set(b)), sorted(set(b) - set(a))
    changed, same = [], []
    for k in sorted(set(a) & set(b)):
        (same if sha256(a[k]) == sha256(b[k]) else changed).append(k)
    note = spec["DIRS"]["note"]
    chnk = {}
    for k in sorted(set(a) & set(b)):
        if os.path.basename(k) != note:
            continue
        la = [l for l in open(a[k], encoding="utf-8").read().splitlines() if l.startswith("CHNK|")]
        lb = [l for l in open(b[k], encoding="utf-8").read().splitlines() if l.startswith("CHNK|")]
        chnk[k] = {"left_only": [l for l in la if l not in lb],
                   "right_only": [l for l in lb if l not in la],
                   "shared": [l for l in la if l in lb]}
    k3 = "T" if (only_l or only_r or changed) else "F"
    doc = {".WRITING": "YMLC", "TICK": k3, "trigger": "DIRS", "checked": now(),
           "left": left, "right": right, "only_left": only_l, "only_right": only_r,
           "changed": changed, "same": same, "chnk": chnk, "execution": "NOT_EXECUTED"}
    out_dir = os.path.join(HERE, spec["ON_TICK"]["emit"])
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, f"tick-dirs-{doc['checked'].replace(':', '')}.yml")
    yaml.safe_dump(doc, open(path, "w", encoding="utf-8"), allow_unicode=True, sort_keys=False)
    print(yaml.safe_dump(doc, allow_unicode=True, sort_keys=False), end="")
    print(f"# written: {path}")
    return 0 if k3 == "T" else 1


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--once", action="store_true")
    ap.add_argument("--repo", default=os.path.abspath(os.path.join(HERE, "..", "..")))
    ap.add_argument("--dirs", nargs=2, metavar=("LEFT", "RIGHT"))
    a = ap.parse_args()

    spec = yaml.safe_load(open(SPEC, encoding="utf-8"))
    if a.dirs:
        return dir_tick(spec, *a.dirs)
    src, trig = spec["SOURCE"], spec["TRIGGER"]
    last = trig["last"]
    if os.path.exists(STATE):
        last = yaml.safe_load(open(STATE, encoding="utf-8")).get("last", last)

    polls = 1 if a.once else trig["max_polls"]
    for i in range(1, polls + 1):
        k3, rec = check(a.repo, src, last)
        if k3 == "T":
            out_dir = os.path.join(HERE, spec["ON_TICK"]["emit"])
            os.makedirs(out_dir, exist_ok=True)
            doc = {".WRITING": "YMLC", "TICK": "T", "poll": i, "checked": now(), "prev_last": last, **rec}
            path = os.path.join(out_dir, f"tick-{rec['stamp'].replace(':', '')}.yml")
            yaml.safe_dump(doc, open(path, "w", encoding="utf-8"), allow_unicode=True, sort_keys=False)
            if spec["ON_TICK"].get("advance_last") == "T":
                yaml.safe_dump({"last": rec["stamp"]}, open(STATE, "w", encoding="utf-8"))
            print(yaml.safe_dump(doc, allow_unicode=True, sort_keys=False), end="")
            print(f"# written: {path}")
            return 0
        if k3 == "U" and a.once:
            print(yaml.safe_dump({"TICK": "U", "checked": now(), **rec}, allow_unicode=True), end="")
            return 2
        if i < polls:
            time.sleep(trig["poll_seconds"])
    print(yaml.safe_dump({"TICK": "F", "checked": now(), "last": last, "polls": polls}), end="")
    return spec["ON_TIMEOUT"]["exit"]


if __name__ == "__main__":
    sys.exit(main())
