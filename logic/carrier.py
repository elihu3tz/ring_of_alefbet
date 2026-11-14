"""carrier.py -- the split ratios as a structural carrier (Qiskit).

Reads out/snapshot.marshal (written by bubbles.jl). One qubit per split along
the stated branch: qubit k is rotated only while every earlier qubit is |0>,
i.e. only while we are still on the reg(s) branch. The probabilities that come
out are compared with the masses Julia computed exactly.

Run:  python carrier.py
"""

import marshal
import math
import pathlib
from fractions import Fraction

from qiskit import QuantumCircuit
from qiskit.circuit.library import RYGate
from qiskit.quantum_info import Statevector

HERE = pathlib.Path(__file__).parent
nodes, eqs, arena = marshal.loads((HERE / "out" / "snapshot.marshal").read_bytes())
# node: (id, kind, name, mass num, mass den, links, parts, addr, note)
by_id = {n[0]: n for n in nodes}


def mass(n):
    return Fraction(n[3], n[4])


def name(n):
    return n[2].decode("latin-1")


chain = []
node = by_id[1]                      # the root register
while node[6]:                       # it has parts
    s, b = by_id[node[6][0]], by_id[node[6][1]]
    chain.append((node, s, b))
    node = s

depth = len(chain)
qc = QuantumCircuit(depth)
for k, (parent, s, b) in enumerate(chain):
    p_small = float(mass(s) / mass(parent))
    theta = 2 * math.acos(math.sqrt(p_small))     # |0> -> small, |1> -> big
    if k == 0:
        qc.ry(theta, 0)
    else:
        qc.append(RYGate(theta).control(k, ctrl_state="0" * k), list(range(k)) + [k])

print(qc.draw(output="text"))
probs = Statevector.from_instruction(qc).probabilities()

print("\npart                      mass (Julia)   carrier (Qiskit)")
rows = [(b, 1 << k) for k, (_, _, b) in enumerate(chain)] + [(chain[-1][1], 0)]
for n, index in rows:
    p = Fraction(float(probs[index])).limit_denominator(10**6)
    mark = "ok" if p == mass(n) else "DIFFERENT"
    print(f"{name(n):<26}{str(mass(n)):<15}{str(p):<10}{mark}")

bugs = [n for n in nodes if n[1] == 3]
print(f"\nbug arena from Zig: {len(arena)} raw bytes, {len(bugs)} bugs, "
      f"first byte of each: {[chr(arena[n[7]]) for n in bugs]}")
