#!/usr/bin/env python3
"""pairs.py <dir of mod3_inversion.py> <check_pulses.pyaml> <mod3-exit/cells.chnk>: the moves 1->2 and 2->1 counted pair by pair, beside inv_score.
Owner, 2026-12-31T00:32:50Z: "להוסיף ולהריץ". inv_score_12 and mod3_hist are the owner's, unchanged; the count is an addition of Claude's.
Two inputs: the 19 moves of "fuse a->b", and the 256 exits as mod3-exit read them back. Reverse: a' = reversed(b), b' = reversed(a).
Exit: 0 the counts hold together, 125 they do not, 2 an input is not whole."""
import re, sys
from collections import Counter
import yaml
sys.dont_write_bytecode = True
sys.path.insert(0, sys.argv[1])
import mod3_inversion as M

def eq(x, y): return "==" if x == y else "!="
def count(name, way, a, b):
    c = Counter((x % 3, y % 3) for x, y in zip(a, b))
    s = M.inv_score_12(M.mod3_hist(a), M.mod3_hist(b))
    print("CHNK|pairs|%s|%s|inv_score=%+.3f|1->2=%d|2->1=%d|1<->2=%d/%d" % (name, way, s, c[1, 2], c[2, 1], c[1, 2] + c[2, 1], len(a)))
    print("CHNK|pairs|%s|%s|all|%s" % (name, way, "|".join("%d->%d=%d" % (*k, n) for k, n in sorted(c.items()))))
    return c

Y = yaml.safe_load(open(sys.argv[2], encoding="utf-8"))["pulses"]
E = [(int(x), int(y)) for x, y in re.findall(r"^CHNK\|exit\|\$status=(\d+)\|255-\$status=(\d+)\|", open(sys.argv[3], encoding="utf-8").read(), re.M)]
if (len(Y["a"]), len(Y["b"]), len(E)) != (19, 19, 256): print("CHNK|pairs|input|exit=2"); sys.exit(2)
ok = True
for name, a, b in (("fuse a->b", Y["a"], Y["b"]), ("exit 0..255", [x for x, _ in E], [y for _, y in E])):
    f, r = count(name, "forward", a, b), count(name, "reverse", b[::-1], a[::-1])
    print("CHNK|pairs|%s|forward%sreverse|1->2|%d|%d|2->1|%d|%d" % (name, eq((f[1, 2], f[2, 1]), (r[1, 2], r[2, 1])), f[1, 2], r[1, 2], f[2, 1], r[2, 1]))
    # by the arithmetic alone, for any a and b: a reverse trades the two counts
    t = (f[1, 2], f[2, 1]) == (r[2, 1], r[1, 2]); ok &= t
    print("CHNK|pairs|%s|1->2 forward%s2->1 reverse, and the other way|arithmetic" % (name, eq(t, True)))
rc = 0 if ok else 125
print("CHNK|mod3-pairs|exit=%d" % rc); sys.exit(rc)
