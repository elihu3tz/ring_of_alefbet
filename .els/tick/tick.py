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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--once", action="store_true")
    ap.add_argument("--repo", default=os.path.abspath(os.path.join(HERE, "..", "..")))
    a = ap.parse_args()

    spec = yaml.safe_load(open(SPEC, encoding="utf-8"))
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
