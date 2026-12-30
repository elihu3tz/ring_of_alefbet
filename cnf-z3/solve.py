# solve.py <file.cnf>: z3 on the clauses, the model put back into every clause without z3, and each row's n, q, branch beside its CHNK line.
# exit: 0 sat, every clause true, every row ==; 125 one of them !=; 20 unsat; 30 unknown.
import re
import sys
import time

import z3

text = open(sys.argv[1], encoding="utf-8").read().splitlines()
nv, nc = map(int, next(x for x in text if x.startswith("p cnf")).split()[2:])
nums = [int(t) for x in text if x and x[0] not in "cp" for t in x.split()]
clauses, c = [], []
for k in nums:
    if k:
        c.append(k)
    else:
        clauses.append(c)
        c = []
v = [None] + [z3.Bool(f"x{i}") for i in range(1, nv + 1)]
lit = lambda k: v[k] if k > 0 else z3.Not(v[-k])
s = z3.Solver()
for c in clauses:
    s.add(z3.Or([lit(k) for k in c]))
t = time.monotonic()
r = s.check()
print(f"CHNK|cnf-z3|z3={z3.get_version_string()}|p cnf {nv} {nc}|clauses read={len(clauses)}|{r}|{(time.monotonic() - t) * 1000:.0f}ms")
if r != z3.sat:
    sys.exit(20 if r == z3.unsat else 30)
m = s.model()
val = [None] + [z3.is_true(m.eval(x, model_completion=True)) for x in v[1:]]
good = sum(any(val[abs(k)] == (k > 0) for k in c) for c in clauses)
bad = len(clauses) != nc or good != nc
print(f"CHNK|cnf-z3|clauses satisfied={good}/{nc}|true={sum(val[1:])}|false={nv - sum(val[1:])}")
s.push()
s.add(z3.Or([v[i] != val[i] for i in range(1, nv + 1)]))
print(f"CHNK|cnf-z3|another model={s.check()}|models={'1' if s.check() == z3.unsat else '>1'}")
s.pop()

row = re.compile(r"s=i\*pi\*\(2\*(\d+)\+([24])/3\).*\|branch=(\d+)\|")
bits = re.compile(r"c row=(\d+) n_bits=(\d+)\.\.(\d+) branch_bits=(\d+)\.\.(\d+) carry_bits=\d+\.\.\d+ q=(\d+)")
num = lambda a, b: sum(val[i] << (i - a) for i in range(a, b + 1))
same = n = 0
want = None
for x in text:
    if (a := row.search(x)) and x.startswith("c "):
        want = (int(a[1]), int(a[2] == "4"), int(a[3]))
    elif (b := bits.match(x)):
        i, na, nb, ba, bb, q = map(int, b.groups())
        got = (num(na, nb), int(val[q]), num(ba, bb))
        ok = got == want and got[2] == got[0] + got[1]
        n, same = n + 1, same + ok
        print(f"CHNK|cnf-z3|row={i}|n={got[0]}|q={got[1]}|branch={got[2]}|{'==' if ok else '!=|' + str(want)}")
print(f"CHNK|cnf-z3|rows=={same}/{n}")
bad |= same != n or n != 16
# one phase flag turned: z3 sees it
s.add(v[59] != val[59])
turned = s.check()
print(f"CHNK|cnf-z3|q of row 1 turned|{turned}")
bad |= turned != z3.unsat
print(f"CHNK|cnf-z3|exit={125 if bad else 0}")
sys.exit(125 if bad else 0)
