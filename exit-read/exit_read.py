#!/usr/bin/env python3
"""exit_read.py: reads a finished run from its logs, from the end to the start, two fields per check:
  returned  what the check returned     exit  the exit of the step it ran in     other = 255-returned     from = what the log says
As handshake/chnk-handshake.mlc and fromExit in sch-k3/in/sch_k3.py have it: 0 the law holds, 125 it breaks, any other value is not decided.
Where a log has a word and not a number, the number is this reader's: T or a==a is 0, F or a==b is 125, U is 2, command not found is 127 (the shell's).
A step's exit=0 does not cover a returned above it. Owner, 2026-12-29: "שיטת קריאת הexit השתנתה, תתעדכן"; "אני מעדיף שזה יסודר בטריגר בגיטהאב".
Usage: exit_read.py <dir with run.json, jobs.json, <job id>.log> [summary file]. Exit: 0 every log was read, 2 a log was not. What was read never changes it."""
import json, re, sys
from pathlib import Path
WORD = {"T": 0, "F": 125, "U": 2}
STAMP = re.compile(r"^\ufeff?\d{4}-\d\d-\d\dT[\d:.]+Z ")

def check(l):
    """(name, from, returned) of one log line, or None."""
    if m := re.match(r"CHNK\|(.+?)\|returned=(\d{1,3})(?:\||$)", l):
        return "|".join(f for f in m[1].split("|") if "==" not in f), "returned", int(m[2])
    if m := re.match(r"CHNK\|(?:feedback|assert)\|(.+)\|([0-9a-f]{32,64})==([0-9a-f]{32,64})(?:\||$)", l):
        return m[1], "equal" if m[2] == m[3] else "differs", 0 if m[2] == m[3] else 125
    if m := re.match(r"CHNK\|(bin\|.+)\|rc=(\d{1,3})$", l): return m[1], "rc", int(m[2])
    if m := re.match(r"CHNK\|(.+?)\|(?:http=.*\|)?expected=(?:\d+\|)?([TFU])$", l): return m[1], m[2], WORD[m[2]]
    if m := re.match(r"(H4 \S+) declared ([TFUB]) verified ([TFUB])\s*$", l):
        return m[1], "declared=%s,verified=%s" % (m[2], m[3]), 0 if m[2] == m[3] else 125
    if m := re.match(r"ASSERT ([A-Z0-9_]+) ([TFU])\s*$", l): return "ASSERT " + m[1], m[2], WORD[m[2]]
    if m := re.match(r"(ANCHOR) holds on all 9 pairs = ([TFU])\s*$", l): return m[1], m[2], WORD[m[2]]
    if m := re.match(r"([\w-]+\.[\w.-]+) ([TFU])$", l): return m[1], m[2], WORD[m[2]]
    if m := re.match(r"\S+: line \d+: (\S+): command not found$", l): return m[1], "command not found", 127
    return None

def steps(text):
    """[(exit, lines)]: a step starts at its Run group; its exit is the runner's own line, 0 when there is none."""
    out = [[0, []]]
    for l in text.splitlines():
        l = STAMP.sub("", l)
        if l.startswith("##[group]Run "): out.append([0, []])
        elif m := re.match(r"##\[error\]Process completed with exit code (\d+)\.", l): out[-1][0] = int(m[1])
        else: out[-1][1].append(l)
    return out

def main(d, summary=None):
    try: run = json.loads((d / "run.json").read_text("utf-8")); jobs = json.loads((d / "jobs.json").read_text("utf-8"))["jobs"]
    except (OSError, ValueError, KeyError) as e: print("CHNK|exit-read|%s|exit=2" % type(e).__name__); return 2
    clean = lambda s: re.sub(r"[\x00-\x1f\x7f]", " ", str(s))[:160]
    wf = clean(run["name"]); print("CHNK|exit-read|%s|run=%d.%d|branch=%s|sha=%s" % (wf, run["id"], run["run_attempt"], clean(run["head_branch"]), run["head_sha"][:7]))
    rows, seen, logs = [], set(), 0
    for j in jobs:
        f = d / ("%d.log" % j["id"])
        rc = d / ("%d.rc" % j["id"])
        if not f.is_file() or not f.stat().st_size or (rc.is_file() and rc.read_text().strip() != "0"): print("CHNK|exit-read|%s|%s|no log|returned=2" % (wf, clean(j["name"]))); continue
        logs += 1
        for x, lines in steps(f.read_text("utf-8", "replace")):
            for l in lines:
                c = check(l)
                if c and (j["id"], c[0], c[2]) not in seen and c[2] < 256: seen.add((j["id"], c[0], c[2])); rows.append((clean(j["name"]), clean(c[0]), c[1], c[2], x))
    if not logs: print("CHNK|exit-read|%s|logs=0|exit=2" % wf); return 2
    out = ["CHNK|%s|%s|from=%s|returned=%d|other=%d|exit=%d" % (j, n, w, r, 255 - r, x) for j, n, w, r, x in reversed(rows)]
    print("--- end to start"); print("\n".join(out))
    holds, breaks = sum(r[3] == 0 for r in rows), sum(r[3] == 125 for r in rows)
    end = "CHNK|exit-read|%s|checks=%d|0=%d|125=%d|not decided=%d" % (wf, len(rows), holds, breaks, len(rows) - holds - breaks)
    print(end)
    if summary:
        with open(summary, "a", encoding="utf-8") as s: s.write("```\n" + "\n".join([l for l in out if "|returned=0|" not in l] + [end]).replace("```", "'''") + "\n```\n")
    return 0 if logs == len(jobs) else 2

if __name__ == "__main__": sys.exit(main(Path(sys.argv[1]), sys.argv[2] if len(sys.argv) > 2 else None))
