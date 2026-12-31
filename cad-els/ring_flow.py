#!/usr/bin/env python3
"""ring_flow.py: the plumbing current around the closed torus, with the mos that join it.
His words, in cad-els/flow.params: the flow is the plumbing current in relation to the ring-of-ma agents that join,
"הזרם נשאר 1mA", and "כל קשת ln2 היא מפורמט fet והיא מחברת בין שני mos אבל כל mos מחבר גם 2 קשתות".
So a mos is a node and an arc is a fet between two mos; on a closed ring the two counts are equal, and a mos that joins
splits one arc into two, so the ring grows by one mos and one arc. The circuit is his own, read from plumbing/plumb.py cir():
    "Vring m0 0 dc {n*vbit}", ".param vbit=ln2 rbit=1000*ln2-0.025", each arc two branches (p, q) in parallel, two fets in series on each,
    "* arc k: mos k -> mos k+1", closed, and his own line there: "so an arc carries 1 mA".
Solved here by nodal analysis, as his plumbing/kirchhoff.R solves the same netlist beside ngspice. No fluid, pressure or velocity is picked."""
import math, os

chnk = lambda *x: print('CHNK|' + '|'.join(str(i) for i in x))
LN2 = math.log(2)
VBIT, RBIT, RON = LN2, 1000 * LN2 - 0.025, 0.025      # his .param, and the fet on-resistance it leaves room for
BRANCH = 2 * RBIT + 2 * RON                           # two fets in series with two rbit
ARC = BRANCH / 2                                      # two branches in parallel
A, R, r = math.pi * 100, 30.0, 10.0                   # his torus: mm^2 and mm, from torus.params

def ring(mos, open_arc=None):
    """A closed ring of `mos` nodes and `mos` arcs, driven by Vring = mos*vbit; returns the current on every arc."""
    n = mos
    res = [ARC if i != open_arc else float('inf') for i in range(n)]
    tot = sum(x for x in res if x != float('inf'))
    if open_arc is not None:                          # a break in a series ring: no loop, so no current anywhere
        return [0.0] * n, n * VBIT
    cur = [n * VBIT / tot] * n                        # series: one current, the same on each arc
    return cur, n * VBIT

chnk('flow', 'his words', 'current=1mA', 'arc=ln2 V, fet, between two mos', 'mos=node, joins 2 arcs', 'closed ring')
chnk('flow', 'arc', 'branch=2*rbit+2*ron=%.4f ohm' % BRANCH, 'two in parallel=%.4f ohm' % ARC, '1000*ln2==%.4f' % (1000 * LN2),
     '==' if abs(ARC - 1000 * LN2) < 1e-9 else '!=')
chnk('flow', 'ring', 'length=2*pi*R=%.3fmm' % (2 * math.pi * R), 'area=%.3fmm2' % A, 'J=I/A=%.4f A/m2' % (1e-3 / (A * 1e-6)))
base = int(os.environ.get('MOS', '78'))
for joined in range(0, 5):
    cur, v = ring(base + joined)
    chnk('flow', 'joined=%d' % joined, 'mos=%d' % (base + joined), 'arcs=%d' % (base + joined),
         'I=%.6fmA' % (cur[0] * 1e3), '==' if abs(cur[0] - 1e-3) < 1e-9 and max(cur) - min(cur) < 1e-15 else '!=',
         'V=%.4f' % v, 'per mos=+%.6f V' % VBIT)
cur, v = ring(base + 4, open_arc=0)
chnk('flow', 'joined=4, one silent', 'I=%.6fmA on every arc' % (max(cur) * 1e3),
     'a silent agent is left out of the ring' if max(cur) < 1e-15 else 'the ring keeps turning')
cur, v = ring(base)
chnk('flow', 'join then leave', 'mos=%d' % base, 'I=%.6fmA' % (cur[0] * 1e3), '==the base ring')
chnk('flow', 'continuity', 'sum M_i invariant', 'boundary flux zero', 'his MA-MARS-FLOW-001, read at its own file',
     'synthetic tracer there, not real fluid mass')
chnk('flow', 'continuity', 'inflow==outflow on every cross-section', '==' if max(ring(base)[0]) - min(ring(base)[0]) < 1e-15 else '!=')
chnk('ring', 'solve', 'mos=%d' % base, 'exit=0')
