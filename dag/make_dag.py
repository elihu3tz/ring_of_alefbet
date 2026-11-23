"""dag/make_dag.py -- the 22 letters א..ת joined by neighbours into one DAG, without opening any git.

Reads only the ref list of the remote (git ls-remote --heads: names and tips). No fetch, no checkout,
no object is read, nothing is pushed to a letter. Writes letters.dag.cells and letters.dot beside itself.

node  = a letter branch and its tip
edge  = every two adjacent letters, 22 edges: א→ב … ש→ת and the closing pair א,ת. Every letter has exactly
        2 edges, to its 2 neighbours. The closing edge is directed א→ת (not ת→א), so every edge still goes
        forward in the order א..ת: the ring is closed as a shape and the structure stays a DAG
proof = the pair branches already on the remote: X.Y / X.Y.2 (X's copy of Y) and Y.X / Y.X.2 (Y's copy of X);
        an edge is 'met' on a side when one of that side's pair branches sits on the neighbour's present tip

Run:  python dag/make_dag.py [remote]        (default remote: origin)
"""
import os, subprocess, sys, time

LETTERS = list('אבגדהוזחטיכלמנסעפצקרשת')
HERE = os.path.dirname(os.path.abspath(__file__))


def refs(remote):
    out = subprocess.run(['git', 'ls-remote', '--heads', remote], capture_output=True, text=True, check=True).stdout
    return {l.split('\t')[1][len('refs/heads/'):]: l.split('\t')[0] for l in out.splitlines()}


def side(r, a, b):
    """a's pair branches for b: (names found, True when one sits on b's tip)."""
    names = [n for n in (f'{a}.{b}', f'{a}.{b}.2') if n in r]
    return names, any(r[n] == r[b] for n in names)


def main():
    r = refs(sys.argv[1] if len(sys.argv) > 1 else 'origin')
    missing = [l for l in LETTERS if l not in r]
    if missing:
        raise SystemExit('no branch for: ' + ' '.join(missing))
    edges = list(zip(LETTERS, LETTERS[1:])) + [(LETTERS[0], LETTERS[-1])]
    order = {l: i for i, l in enumerate(LETTERS)}
    assert all(order[a] < order[b] for a, b in edges)            # every edge goes forward: acyclic
    nb = {l: [] for l in LETTERS}
    for a, b in edges:
        nb[a].append(b); nb[b].append(a)
    assert all(len(set(v)) == 2 for v in nb.values())            # each letter: 2 edges, 2 neighbours

    cells = ['# dag: the letters א..ת by neighbours, from the remote ref list only (git ls-remote); no git opened, no letter written',
             '# dag at ' + time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()) + ' UTC',
             f'one dag=nodes {len(LETTERS)}|edges {len(edges)}|every letter 2 edges to its 2 neighbours|source א|sink ת|topological order ' + ' '.join(LETTERS)]
    for l in LETTERS:
        ins = [a for a, b in edges if b == l]
        outs = [b for a, b in edges if a == l]
        cells.append(f'node {l}={r[l][:12]}|edges 2|in {" ".join(ins) or "-"}|out {" ".join(outs) or "-"}')
    dot = ['digraph letters {', '  rankdir=RL;', '  node [shape=box];']
    dot += [f'  "{l}" [label="{l}\\n{r[l][:7]}"];' for l in LETTERS]
    both = 0
    for a, b in edges:
        fn, fm = side(r, a, b)
        bn, bm = side(r, b, a)
        both += fm and bm
        cells.append(f'edge {a}→{b}={a} holds {b}: {" ".join(fn) or "-"} {"met" if fm else "behind"}'
                     f'|{b} holds {a}: {" ".join(bn) or "-"} {"met" if bm else "behind"}')
        dot.append(f'  "{a}" -> "{b}"' + ('' if fm and bm else ' [style=dashed]') + ';')
    dot.append('}')
    cells.append(f'held dag met={both} of {len(edges)} edges met on both sides|behind = the pair branch sits on an older tip of the neighbour, or there is none (-)')
    cells.append('held edge א→ת=the closing pair of the ring, directed forward like every other edge, so there is no cycle|'
                 'not(edge ת→א): that direction would turn the DAG into a loop')
    hosts = [f'{l}.main' for l in LETTERS if f'{l}.main' in r]
    cells.append('held main=' + ' '.join(hosts) + f'|main {r["main"][:12]}|outside the letter DAG')
    for name, lines in (('letters.dag.cells', cells), ('letters.dot', dot)):
        with open(os.path.join(HERE, name), 'w', encoding='utf-8', newline='\n') as f:
            f.write('\n'.join(lines) + '\n')
    print('\n'.join(cells))


if __name__ == '__main__':
    main()
