# lanes.py <3|4> <forward|reverse> <chnk_branch.cnf> <model.bits> <out.lean> [flip]: the form of satlib-lean-matrix.yml.
# one formula per record (16 records, 88 variables each) and the model put into it, := rfl; reverse = records 16..1.
# flip = number of one variable whose bit is turned: Lean refuses that file.
import sys
eng, direction, cnf, model, out = sys.argv[1:6]
flip = int(sys.argv[6]) if len(sys.argv) > 6 else 0
B, T, F, neg = ('bool', 'tt', 'ff', 'bnot') if eng == '3' else ('Bool', 'true', 'false', 'Bool.not')
cl = [[int(x) for x in l.split()[:-1]] for l in open(cnf) if l[0] not in 'cp']
bits = list(open(model).read().strip())
if flip:
    bits[flip - 1] = '10'[int(bits[flip - 1])]


def bal(xs, op, i):
    if not xs:
        return i
    if len(xs) == 1:
        return xs[0]
    k = len(xs) // 2
    return '(' + bal(xs[:k], op, i) + ' ' + op + ' ' + bal(xs[k:], op, i) + ')'


rec = [[] for _ in range(16)]
for c in cl:
    (r,) = {(abs(x) - 1) // 88 for x in c}
    rec[r].append([(abs(x) - 88 * r) * (1 if x > 0 else -1) for x in c])
assert len(bits) == 1408 and sum(map(len, rec)) == 4208
o = []
for r in (range(16) if direction == 'forward' else range(15, -1, -1)):
    e = bal([bal([f'x{x}' if x > 0 else f'({neg} x{-x})' for x in c], '||', F) for c in rec[r]], '&&', T)
    o += [f"def formula_{r+1} (" + ' '.join(f'x{i}' for i in range(1, 89)) + f" : {B}) : {B} := {e}",
          f"example : formula_{r+1} " + ' '.join(T if b == '1' else F for b in bits[88 * r:88 * r + 88]) + f" = {T} := rfl"]
open(out, 'w').write('\n'.join(o) + '\n')
