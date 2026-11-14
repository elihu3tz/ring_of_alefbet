"""s is never solved: each turn takes log of the turn before, one line per turn, and every
turn is kept. A real s below 1 gives a log that leaves the real line by itself, as +iπ:
no minus is ever written, the half turn appears on its own.
  python turns.py <start> <turns>
"""
import cmath, sys
sys.stdout.reconfigure(encoding='utf-8')
s, n = complex(sys.argv[1]), int(sys.argv[2])
prev = None
for t in range(n + 1):
    step = '' if prev is None else f'   turn moved by {abs(s - prev):.3e}'
    print(f'{t:3d}  s = {s.real:+.10f} {s.imag:+.10f}i{step}')
    prev, s = s, cmath.log(s)
