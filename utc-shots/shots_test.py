#!/usr/bin/env python3
"""shots_test.py: the trigger, the slots and the two snippets, without the clock. Exit 0 when every row is as expected; a counter row is expected to answer 125."""
import os, subprocess, sys, tempfile
from pathlib import Path
sys.dont_write_bytecode = True; sys.path.insert(0, str(Path(__file__).resolve().parent)); import shots as X
rc = 0
def say(ok, want, *n):
    global rc
    rc = rc or (0 if ok == want else 1); print("CHNK|test|" + "|".join(map(str, n)) + "|exit=%d%s" % (0 if ok else 125, "" if want else "|counter"))
a = X.sec("2026-12-31T00:00:00Z")
def fires(seconds): k = X.Trigger(); return [(s, k.meet) for s in seconds if k(s)], k.ok
f, ok = fires(range(a, a + 14400)); at = [s for s, _ in f]
say(ok and len(f) == 300 and all(m for _, m in f) and {y - x for x, y in zip(at, at[1:])} == {48} and {s % 48 for s in at} == {36}, True, "a slot of 4 hours, second by second", "shots=%d" % len(f), "every 48 s, all on VA == VB")
g, ok = fires(range(a + 7, a + 14400)); say([s for s, _ in g] == at, True, "started 7 s later", "the same seconds")
g, ok = fires([s for s in range(a, a + 480) if s != a + 100]); say(ok, False, "one second skipped")
g, ok = fires([s for s in range(a, a + 480) if s != a + 84]); say(all(m for _, m in g), False, "the second of the meeting skipped", "it falls later, VA != VB")
t = X.sec; b = t("2026-12-31T04:00:00Z")
say(X.slot(t("2026-12-31T03:28:10Z"), "schedule") == (b, b + 14400), True, "slot", "clock start 03:28 owns 04:00-08:00")
say(X.slot(t("2026-12-31T04:07:00Z"), "schedule") == (t("2026-12-31T04:07:00Z"), b + 14400), True, "slot", "late clock start 04:07 owns 04:07-08:00")
say(X.slot(t("2026-12-31T01:10:00Z"), "push") == (t("2026-12-31T01:10:00Z"), b), True, "slot", "push 01:10 owns 01:10-04:00")
def count(seq, name, want):
    with tempfile.TemporaryDirectory() as d:
        p = Path(d) / "els/runs"; p.mkdir(parents=True); (p / "runs.chnk").write_text("".join("CHNK|RUN|1.1.%d|h%d|YMLC_STATE=SAME|YMLC_SHA256=%s\n" % (i, i, c * 64) for i, c in enumerate(seq)))
        q = subprocess.run([sys.executable, "-B", str(X.HERE / "abba.py")], env=dict(os.environ, RUNNER_TEMP=d), capture_output=True, text=True, stdin=subprocess.DEVNULL)
    got = tuple(int(l.split("=")[1]) for l in q.stdout.splitlines() if "_count=" in l); say(q.returncode == 0 and got == want, True, "abba.py", name, "strict,collapsed,revisits=%s" % (got,))
count("aaaa", "one value", (0, 0, 0)); count("abba", "ABBA", (1, 1, 0)); count("aabaa", "ABA", (0, 1, 0)); count("abca", "back after two others", (0, 0, 1)); count("abcd", "four values", (0, 0, 0))
print("CHNK|test|end|exit=%d" % rc); sys.exit(rc)
