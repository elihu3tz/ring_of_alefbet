"""dag/make_dag.py -- the 22 letters א..ת joined by neighbours into one DAG, without opening any git.

Reads only the ref list of the remote (git ls-remote --heads: names and tips). No fetch, no checkout,
no object is read, nothing is pushed to a letter. Writes letters.dag.cells and letters.dot beside itself.

node  = a letter branch and its tip
edge  = letter -> next letter (א→ב … ש→ת), 21 edges; ת→א is the ring's closing step and is left out,
        because with it the graph is a cycle, not a DAG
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
    edges = list(zip(LETTERS, LETTERS[1:]))
    order = {l: i for i, l in enumerate(LETTERS)}
    assert all(order[a] < order[b] for a, b in edges)            # every edge goes forward: acyclic

    cells = ['# dag: the letters א..ת by neighbours, from the remote ref list only (git ls-remote); no git opened, no letter written',
             '# dag at ' + time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()) + ' UTC',
             f'one dag=nodes {len(LETTERS)}|edges {len(edges)}|source א|sink ת|topological order ' + ' '.join(LETTERS)]
    for l in LETTERS:
        i = order[l]
        cells.append(f'node {l}={r[l][:12]}|in {LETTERS[i-1] if i else "-"}|out {LETTERS[i+1] if i < 21 else "-"}')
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
    cells.append(f'held dag met={both} of {len(edges)} edges met on both sides|behind = the pair branch sits on an older tip of the neighbour')
    cells.append('not(edge ת→א)=the closing step of the ring; kept out so the structure stays a DAG|' +
                 ('ת.א ' + r['ת.א'][:12] if 'ת.א' in r else 'no ת.א on the remote'))
    hosts = [f'{l}.main' for l in LETTERS if f'{l}.main' in r]
    cells.append('held main=' + ' '.join(hosts) + f'|main {r["main"][:12]}|outside the letter DAG')
    for name, lines in (('letters.dag.cells', cells), ('letters.dot', dot)):
        with open(os.path.join(HERE, name), 'w', encoding='utf-8', newline='\n') as f:
            f.write('\n'.join(lines) + '\n')
    print('\n'.join(cells))


if __name__ == '__main__':
    main()
