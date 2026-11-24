"""dag/make_dag.py -- the letters joined by neighbours into one DAG, without opening any git.

Reads only the ref list of the remote (git ls-remote --heads: names and tips). No fetch, no checkout,
no object is read, nothing is pushed to a letter. Writes letters.dag.cells and letters.dot beside itself.

node  = a letter; the 22 letters א..ת have a branch and a tip, the 5 final letters ך ם ן ף ץ have none
edge  = two adjacent letters; every letter has exactly 2 edges, to its 2 neighbours
pair א,ת compared with the rest: every other pair is one rank apart (ב is next to א), the pair א,ת is 21 ranks
        apart (1 and 400) and has no pair branch: a direct edge between them lags behind all the others.
fix   = the final letters. In gematria they continue after ת: ך 500, ם 600, ן 700, ף 800, ץ 900, and then
        א again as 1000 (אלף). So ת reaches א by ת→ך→ם→ן→ף→ץ→א, six edges of one rank each, like every
        other edge. 27 letters, 27 edges.
dag   = the last edge (ץ, א) is written א→ץ, so every edge goes forward in the order א..ת ך..ץ: the ring
        is closed as a shape and no directed cycle forms.
proof = the pair branches already on the remote: X.Y / X.Y.2 (X's copy of Y) and Y.X / Y.X.2 (Y's copy of X);
        a side is 'met' when one of its pair branches sits on the neighbour's present tip

Run:  python dag/make_dag.py [remote]        (default remote: origin)
"""
import os, subprocess, sys, time

BASE = list('אבגדהוזחטיכלמנסעפצקרשת')
FINAL = dict(zip('ךםןףץ', 'כמנפצ'))                       # final letter -> the letter it is a form of
LETTERS = BASE + list(FINAL)
VALUE = {l: (i % 9 + 1) * 10 ** (i // 9) for i, l in enumerate(LETTERS)}     # 1..9, 10..90, 100..900
HERE = os.path.dirname(os.path.abspath(__file__))


def refs(remote):
    out = subprocess.run(['git', 'ls-remote', '--heads', remote], capture_output=True, text=True, check=True).stdout
    return {l.split('\t')[1][len('refs/heads/'):]: l.split('\t')[0] for l in out.splitlines()}


def side(r, a, b):
    """a's pair branches for b: (names found, state)."""
    names = [n for n in (f'{a}.{b}', f'{a}.{b}.2') if n in r]
    if not names:
        return '-', 'none'
    return ' '.join(names), 'met' if b in r and any(r[n] == r[b] for n in names) else 'behind'


def main():
    r = refs(sys.argv[1] if len(sys.argv) > 1 else 'origin')
    missing = [l for l in BASE if l not in r]
    if missing:
        raise SystemExit('no branch for: ' + ' '.join(missing))
    order = {l: i for i, l in enumerate(LETTERS)}
    edges = list(zip(LETTERS, LETTERS[1:])) + [(LETTERS[0], LETTERS[-1])]
    assert all(order[a] < order[b] for a, b in edges)            # every edge goes forward: acyclic
    nb = {l: set() for l in LETTERS}
    for a, b in edges:
        nb[a].add(b); nb[b].add(a)
    assert all(len(v) == 2 for v in nb.values())                 # each letter: 2 edges, 2 neighbours

    tip = lambda l: r[l][:12] if l in r else 'no branch'
    cells = ['# dag: the letters by neighbours, from the remote ref list only (git ls-remote); no git opened, no letter written',
             '# dag at ' + time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()) + ' UTC',
             f'one dag=nodes {len(LETTERS)}|edges {len(edges)}|every letter 2 edges to its 2 neighbours|source א|sink ץ'
             '|topological order ' + ' '.join(LETTERS)]
    for l in LETTERS:
        ins = [a for a, b in edges if b == l]
        outs = [b for a, b in edges if a == l]
        form = f'|final form of {FINAL[l]} {tip(FINAL[l])}' if l in FINAL else ''
        cells.append(f'node {l}={tip(l)}|value {VALUE[l]}|in {" ".join(ins) or "-"}|out {" ".join(outs) or "-"}{form}')
    dot = ['digraph letters {', '  rankdir=RL;', '  node [shape=box];']
    dot += [f'  "{l}" [label="{l} {VALUE[l]}\\n{tip(l)[:9]}"' + (' style=dashed' if l in FINAL else '') + '];' for l in LETTERS]
    count = {'met': 0, 'behind': 0, 'none': 0}
    for a, b in edges:
        closing = (a, b) == (LETTERS[0], LETTERS[-1])
        step = '1000-900' if closing else f'{VALUE[b]}-{VALUE[a]}'
        fn, fs = side(r, a, b)
        bn, bs = side(r, b, a)
        state = 'met' if fs == bs == 'met' else 'none' if fs == bs == 'none' else 'behind'
        count[state] += 1
        cells.append(f'edge {a}→{b}=rank step 1|value step {step}|{a} holds {b}: {fn} {fs}|{b} holds {a}: {bn} {bs}')
        dot.append(f'  "{a}" -> "{b}"' + ('' if state == 'met' else ' [style=dashed]') + ';')
    dot.append('}')
    a, t = BASE[0], BASE[-1]
    cells.append(f'held compare {a},{t}=direct: rank step {order[t] - order[a]}, values {VALUE[a]} and {VALUE[t]}, '
                 f'pair branches {side(r, a, t)[1]}|every other pair: rank step 1|the direct edge is the only one that skips letters')
    cells.append(f'held fix final letters={t}→' + '→'.join(FINAL) + f'→{a}|6 edges of rank step 1, value step 100 each: '
                 '400 500 600 700 800 900 1000|א closes the count as 1000|not(edge א→ת): replaced by this path')
    cells.append(f'held dag state=met on both sides {count["met"]}|behind on a side {count["behind"]}|no pair branch {count["none"]}'
                 f'|of {len(edges)} edges|behind = a pair branch sits on an older tip of the neighbour')
    cells.append('held edge א→ץ=the pair ץ,א (900, 1000) written forward like every other edge, so there is no cycle'
                 '|not(edge ץ→א): that direction would turn the DAG into a loop')
    hosts = [f'{l}.main' for l in LETTERS if f'{l}.main' in r]
    cells.append('held main=' + ' '.join(hosts) + f'|main {r["main"][:12]}|outside the letter DAG')
    for name, lines in (('letters.dag.cells', cells), ('letters.dot', dot)):
        with open(os.path.join(HERE, name), 'w', encoding='utf-8', newline='\n') as f:
            f.write('\n'.join(lines) + '\n')
    print('\n'.join(cells))


if __name__ == '__main__':
    main()
