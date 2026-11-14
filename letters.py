"""Derivatives named by letters. א lives in the kernel (what core did with א's cells),
ב lives in git (its cells as held). Each next letter is the difference between the two before
it: what one holds and the other does not, on both sides -- nothing is dropped, the shared part
is just not repeated. Letters carry their UTF-8 bytes and their gematria; 27 letters with the
finals are 3 boxes of 9 (units, tens, hundreds), the 3x3 sudoku of the memory: a center (#F)
and 8 around it.
  python letters.py <git-dir> <kernel log of א> <cells of ב> <out dir>
"""
import re, subprocess, sys
sys.stdout.reconfigure(encoding='utf-8')
gd, klog, bcells, out = sys.argv[1:5]
G = lambda *a: subprocess.run(['git', '--git-dir', gd, *a], capture_output=True).stdout.decode('utf-8', 'replace')
ABC = 'אבגדהוזחטיכלמנסעפצקרשתךםןףץ'
GEM = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 20, 30, 40, 50, 60, 70, 80, 90, 100, 200, 300, 400, 500, 600, 700, 800, 900]
STAMP = re.compile(r'^\d\d:\d\d:\d\d ')
cells = lambda text: {l.strip() for l in text.splitlines() if l.strip()}
alef = cells(STAMP.sub('', '\n'.join(STAMP.sub('', l) for l in G('cat-file', 'blob', klog).splitlines())))
bet = cells(open(bcells, encoding='utf-8').read())
seq = [alef, bet]
while len(seq) < len(ABC):
    seq.append(seq[-2] ^ seq[-1])          # what the two before hold apart
for i, s in enumerate(seq):
    same = next((j for j in range(i) if seq[j] == s), None)
    box, pos = divmod(i, 9)
    print(f'{ABC[i]} gematria {GEM[i]:3}  utf8 {ABC[i].encode().hex(" ")}  box {box + 1} cell {pos}{" (#F center)" if pos == 4 else ""}'
          f'  cells {len(s):3}' + (f'   = {ABC[same]} again' if same is not None else ''))
    if i == 2:
        open(f'{out}/return_03.cells', 'w', encoding='utf-8', newline='\n').write(
            '\n'.join(sorted(c.replace('/', '|') for c in s)) + '\n')
