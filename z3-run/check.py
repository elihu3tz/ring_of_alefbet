# check.py <label> <z3 stdout> [rows]: every numbered check of an SMT file, the expected value it echoes against the value z3 gives.
# exit: 0 every check ==, 125 a check !=, 2 a line that cannot be read. rows: writes the lines of gram/logs/gates-z3.tsv.
import re
import sys

label, out = sys.argv[1], open(sys.argv[2], encoding="utf-8").read().splitlines()
head = re.compile(r"(\d\d) (.*?)\s+expect(?:ed)? (sat|unsat)")
rows, i = [], 0
while i < len(out):
    m = head.fullmatch(out[i].strip('"'))
    if m:
        got = out[i + 1].strip() if i + 1 < len(out) else "none"
        if got not in ("sat", "unsat", "unknown"):
            print(f"CHNK|z3|{label}|{m[1]}|got={got}|exit=2")
            sys.exit(2)
        rows.append((m[1], m[2], m[3], got))
        i += 1
    i += 1
if not rows:
    print(f"CHNK|z3|{label}|checks=0|exit=2")
    sys.exit(2)
diffs = sum(e != g for _, _, e, g in rows)
for n, name, e, g in rows:
    print(f"CHNK|z3|{label}|{n}|{name}|expected={e}|got={g}|{'==' if e == g else '!='}")
print(f"CHNK|z3|{label}|checks={len(rows)}|match={len(rows) - diffs}|mismatch={diffs}")
if len(sys.argv) > 3:
    with open(sys.argv[3], "w", encoding="utf-8") as f:
        for n, name, e, g in rows:
            f.write(f"{n} {name}\texpected {e}\tgot {g}\t{'MATCH' if e == g else 'DIFF'}\n")
        f.write(f"checks {len(rows)} diffs {diffs}\n")
sys.exit(125 if diffs else 0)
