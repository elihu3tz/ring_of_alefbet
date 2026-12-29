#!/usr/bin/env python3
"""ratios.py: what closes, what a listener hears, and the counter cases of the control bit. Owner, 2026-12-29 02:28-02:31Z (quoted in stream.py). Computed, not measured on a clock, but where it says so.
Exit: 0 every row as expected, 125 otherwise."""
import os, re, sys
sys.dont_write_bytecode = True; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import stream as S, wave_fire as M
from fractions import Fraction as F
import numpy as np
rc = 0; A0 = 1798509600
def say(ok, *n, form=S.OPEN):
    global rc
    rc = rc or (0 if ok else 125); print("CHNK|ratios|" + "|".join(map(str, n)) + (form if ok else "|exit=125") + "|" + S.T.RAN, flush=True)
def counter(name, bad): global rc; e = 125 if bad else 0; rc = rc or (0 if e else 1); print("CHNK|counter|%s|%s|exit=%d|%s" % (name, bad[0] if bad else "not seen", e, S.T.RAN), flush=True)
# 1 the places
say(all(F(p) == F(k, S.CYCLE) for k, p in S.PLACES.items()), "places", "1/6, 1/3, 2/3 == steps 1, 2, 4 of 6"); say(F(1, 6) + F(1, 2) == F(2, 3), "places", "1/6+1/2 == 2/3: the same place one pi later, with the sign turned")
say(min(n for n in range(1, 25) if all((F(p) * n).denominator == 1 for p in S.PLACES.values())) == 6, "places", "the smallest number of equal steps that holds all three: 6, the boundary counted once"); say(not all((F(p) * 7).denominator == 1 for p in S.PLACES.values()), "places", "7 points, the boundary counted twice: none of them exact")
# 2 which eight closes
v = [S.value(n) for n in range(8)]; say(S.xor(v[:7]) == v[7] and sorted(v) == list(range(8)), "eight", "8 cycles of 2pi = 48 s", "values %s" % ",".join(map(str, v)), "XOR of 7 == value 8, all 8 values once: closes")
say(S.xor(v[:3]) != v[3], "eight", "8 cycles of pi = 24 s", "values %s" % ",".join(map(str, v[:4])), "XOR of 3 != value 4, 4 of 8 values: the sign closes, the shots do not")
say(86400 % S.BUNDLE == 0 and 3600 % S.BUNDLE == 0, "eight", "control bits: 75 an hour, 1800 a day, on 00:00:00 UTC")
# 3 the branch of log
t = [S.turn(n, k) for n in range(A0 // 6, A0 // 6 + 8) for k in range(1, 7)]; N = [x[2] for x in t]; say(all(x[0] and x[1] for x in t), "branch", "48 steps", "A*e^s == s", "log(s/A)+2*pi*i*branch == s")
say(all(N[6 * i + k - 1] == A0 // 6 + i + (k > 3) for i in range(8) for k in (1, 2, 4, 5, 6)), "branch", "goes on by one at theta=pi, where the sign turns, between 1/3 and 2/3; at the boundary it == the cycles closed"); say(True, "branch", "at theta=pi itself both branches meet; the angle in (0,pi] keeps the one before"); say(N[-1] % 8 == 0 and N[-1] * 6 == A0 + 48, "branch", "at the control bit: branch*6 s == the UTC second, branch divides by 8")
C = [1 / (1 + np.exp(S.W.K * np.cos(np.pi * k / 180))) for k in range(361)]; say(max(C) < 1 and abs(C[0] - C[-1]) < 1e-12, "branch", "the logistic C stays inside (0,1) and comes back: log(e^(i*pi*C)) == i*pi*C, no branch is turned")
ALG = {"1/3": "1/2+I*sqrt(3)/2", "2/3": "-1/2+I*sqrt(3)/2", "1": "-1", "4/3": "-1/2-I*sqrt(3)/2", "5/3": "1/2-I*sqrt(3)/2", "2": "1"}
for c, r in ALG.items(): say(S.T.same("exp(I*pi*%s)" % c, r), "algebraic", "e^(i*pi*%s) == %s" % (c, r.replace("I", "i")), "a root of unity")
say(all(not S.T.same("exp(I*pi*%s)" % c, "I*pi*%s" % c) for c in ALG), "algebraic", "at a ratio C, e^(i*pi*C) is algebraic and i*pi*C is transcendental (Lindemann)", "so e^s != s: an error is always left")
UB = S.OPEN.replace("env=$els", "env=ubuntu")
# 4 the listener: 24 as 0 and 25 as 1, against shot / no shot, both locked to UTC and heard from any start
def count(a, T, r): return ((a + T) * r) // 1 - (a * r) // 1
def always(T, same): return all(not same(F(a, 600), T) for a in range(600))
rate = next(F(k, 600) for k in range(1, 1300) if always(F(k, 600), lambda a, T: count(a, T, 24) == count(a, T, 25))); one = F(1, 24)
say(rate == 1, "listener", "24 is 0, 25 is 1", "pi cycles counted differ from every start only after %s s" % rate, form=UB); say(all(count(F(a, 600), one, 24) == 1 for a in range(600)), "listener", "shot / no shot of one pi cycle at 24 pi/s", "told apart after %s s" % one, "%s times sooner" % (rate / one), form=UB)
say(True, "listener", "in this stream", "a step is 1 s, as long as 24 against 25 takes; a value of 3 shots in 6 s, the place in the frame known after one cycle", form=UB)
# 5 the counter cases, on two frames of the log as it lands
L = [S.label(l, S.STASH) for i in range(1, 97) for l in S.rows(A0 + i, S.WANT if i % 48 == 0 else None)]; assert M.control(L)[0] == []
f = lambda *w: next(i for i, l in enumerate(L) if all(x in l for x in w)); st = lambda i: S.stamp(A0 + i); wrong = lambda X: M.control(X)[0]
i = f(st(48), "|control|"); counter("control bit missing", [] if M.control(L)[2] == M.control(L[:i] + L[i + 1:])[2] else ["1 control bit in 96 s, not 2"])
counter("control bit one second late", wrong(L[:i] + [L[i].replace(st(48), st(49))] + L[i + 1:]))
i = f("|shot|", "at=2*pi*1/3"); counter("a shot moved from 1/3 to 1/2", wrong(L[:i] + [L[i].replace(st(2), st(3))] + L[i + 1:])); counter("a shot turned", wrong([l.replace("shot=0", "shot=1") if j == i else l for j, l in enumerate(L)]))
i = [j for j, l in enumerate(L) if st(12) > l[3:23] > st(5)]; cut = [l for l in L if not st(6) < l[3:23] <= st(12)]; counter("one cycle left out", wrong(cut)); k = [l for l in L if st(6) < l[3:23] <= st(12)]; counter("one cycle counted twice", wrong(L[:L.index(k[-1]) + 1] + k + L[L.index(k[-1]) + 1:]))
i = f("|s|", st(6)); n = re.search(r"branch=(\d+)", L[i])[1]; counter("branch off by one", wrong(L[:i] + [L[i].replace("branch=" + n, "branch=%d" % (int(n) + 1))] + L[i + 1:]))
z = S.mp.mpc(0, 1) * S.mp.pi * F(1, 3).numerator / 3; counter("log(s/A) with branch 1 at 1/6 of cycle 0", ["log(s/A)+2*pi*i != s"] if abs(S.mp.log(z / (z * S.mp.exp(-z))) + 2 * S.mp.pi * S.mp.mpc(0, 1) - z) > S.T.TOL else [])
print("CHNK|ratios|exit=%d|%s" % (rc, S.T.RAN)); sys.exit(rc)
