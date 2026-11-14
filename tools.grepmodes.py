"""One grep, three modes, run as parallel processes over the same observations.
  num  : which numbers recur, in which files, and the numeric forms (digits lifted to ·)
  diff : grepdiffs -- the line distances between consecutive hits of the same number.
         Kirchhoff (a loop): the gaps around the file, closed back to the first hit, sum to
         the file's length. If a hit were lost the loop would not close.
  byte : 80 columns = 8 decades of 10 = one byte per line. Bit d is set when decade d
         carries text. Whatever runs past column 80 is the line's tail.
Names are not chosen: a line is named by its byte, a number by its gaps -- ns/<mode>/<name>.
"""
import re, sys
from collections import Counter, defaultdict
from fractions import Fraction as F
sys.stdout.reconfigure(encoding='utf-8')
mode, files = sys.argv[1], sys.argv[2:]
NUM = re.compile(r'(?<![\w#])\d+(?://\d+|/\d+)?(?![\w])')
text = {f: open(f, encoding='utf-8', errors='replace').read().splitlines() for f in files}
short = {f: f.replace('\\', '/').split('/')[-1] for f in files}

if mode == 'num':
    where, total, forms = defaultdict(set), Counter(), Counter()
    for f, ls in text.items():
        for l in ls:
            for m in NUM.findall(l):
                total[m] += 1; where[m].add(short[f])
            forms[NUM.sub('·', l).strip()[:70]] += 1
    every = [n for n in total if len(where[n]) == len(files)]
    print(f'num: {len(total)} distinct numbers, {sum(total.values())} hits')
    print('  in every file:', ' '.join(sorted(every, key=lambda n: -total[n])))
    print('  most recurring:', ' '.join(f'{n}×{c}' for n, c in total.most_common(16)))
    print('  forms that recur most (numbers lifted):')
    for k, c in forms.most_common(6): print(f'    ×{c:4}  {k}')

if mode == 'diff':
    for f, ls in text.items():
        hits = defaultdict(list)
        for i, l in enumerate(ls, 1):
            for m in set(NUM.findall(l)): hits[m].append(i)
        print(f'diff: {short[f]}  ({len(ls)} lines)')
        closed = 0
        names = Counter()
        for n, at in sorted(hits.items(), key=lambda kv: -len(kv[1])):
            gaps = [b - a for a, b in zip(at, at[1:])] + [len(ls) - at[-1] + at[0]]   # the wrap closes the loop
            closed += sum(gaps) == len(ls)
            names[tuple(sorted(set(gaps[:-1])))] += 1
            if len(at) >= 4 and len(names) <= 6 and names[tuple(sorted(set(gaps[:-1])))] == 1:
                print(f'   {n:>8}  hits {len(at):4}  gaps {Counter(gaps[:-1]).most_common(3)}')
        print(f'   Kirchhoff: {closed} of {len(hits)} loops close (sum of gaps = {len(ls)})')
        const = sum(c for k, c in names.items() if len(k) == 1)
        print(f'   numbers whose gaps are one constant (a period): {const} of {len(hits)}')

if mode == 'byte':
    for f, ls in text.items():
        bs, tail = [], 0
        for l in ls:
            b = sum(1 << d for d in range(8) if l[10 * d:10 * d + 10].strip())
            bs.append(b); tail += max(0, len(l) - 80)
        c = Counter(bs)
        runs = sum(1 for a, b in zip(bs, bs[1:]) if a == b)
        print(f'byte: {short[f]}  {len(bs)} lines -> {len(c)} distinct bytes ({F(len(c), len(bs))}),'
              f' same as the line before: {runs}, tail past col 80: {tail} chars')
        print('   ns/byte/' + '  ns/byte/'.join(f'{b:02x}×{n}' for b, n in c.most_common(6)))
        pair = sum(n for b, n in c.items() if (256 - b) % 256 in c)          # with its complement, as in STD
        print(f'   lines whose byte has its complement present too: {pair} of {len(bs)}')
