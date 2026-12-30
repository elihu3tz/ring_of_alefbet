# solve.py <file.cnf>...: z3 on the clauses, the model put back into every clause without z3, whether it is the only one, and the last clause turned.
# exit: 0 every file sat, every clause true; 125 a clause not true or the turn not seen; 20 unsat; 30 unknown.
import os
import sys

import z3

rc = 0
for path in sys.argv[1:]:
    name = os.path.basename(path)
    text = [x for x in open(path, encoding="utf-8").read().splitlines() if x and x[0] != "c"]
    nv, nc = map(int, text[0].split()[2:])
    clauses = [[int(k) for k in x.split()[:-1]] for x in text[1:]]
    v = [None] + [z3.Bool(f"x{i}") for i in range(1, nv + 1)]
    lit = lambda k: v[k] if k > 0 else z3.Not(v[-k])
    s = z3.Solver()
    for c in clauses:
        s.add(z3.Or([lit(k) for k in c]))
    r = s.check()
    print(f"CHNK|envelope-z3|{name}|z3={z3.get_version_string()}|p cnf {nv} {nc}|clauses read={len(clauses)}|{r}")
    if r != z3.sat:
        sys.exit(20 if r == z3.unsat else 30)
    m = s.model()
    val = [None] + [z3.is_true(m.eval(x, model_completion=True)) for x in v[1:]]
    good = sum(any(val[abs(k)] == (k > 0) for k in c) for c in clauses)
    s.push()
    s.add(z3.Or([v[i] != val[i] for i in range(1, nv + 1)]))
    other = s.check()
    s.pop()
    s.add([z3.Not(lit(k)) for k in clauses[-1]])
    turned = s.check()
    if nv <= 64:
        print(f"CHNK|envelope-z3|{name}|x1..x{nv}={''.join(str(int(b)) for b in val[1:])}")
    print(f"CHNK|envelope-z3|{name}|clauses satisfied={good}/{nc}|another model={other}|last clause turned={turned}")
    if good != nc or len(clauses) != nc or turned != z3.unsat:
        rc = 125
print(f"CHNK|envelope-z3|cnf|exit={rc}")
sys.exit(rc)
