"""dag/make_branches.py -- the letters' DAG made on GitHub by fork and branch only, by addition, by gematria.

Nothing is committed, merged, moved, forced or deleted: every step is one new branch that points at a commit
which is already on the remote (a fork of a letter's tip). All of them are under this session's own name, nasm/dag/,
so no branch here speaks in a letter's name.

node  = a letter is already a branch. The 5 final letters have none: each is opened as a fork of its letter,
        nasm/dag/<value> at the tip of the letter it is a form of (ך 500 of כ, ם 600 of מ, ן 700 of נ, ף 800 of פ, ץ 900 of צ).
edge  = X→Y is one branch, named by the addition of the two gematria values, nasm/dag/<x>+<y>, at the tip of X:
        a fork of X that is named toward Y. 27 edges, the same as dag/letters.dag.cells; the closing one is
        900+1000 (ץ and א, with א as 1000) and sits on א's tip, the source of that edge in the DAG.
order = added in rising gematria: nodes 500..900, then edges by the value of their source.

Run:  python dag/make_branches.py           (plan only: prints what would be added)
      python dag/make_branches.py push      (adds the branches that are not there yet, one push each, never forced)
"""
import os, subprocess, sys, time
import make_dag as D

PREFIX = 'nasm/dag/'
VALUE = D.VALUE


def plan(r):
    steps = []                                             # (branch, sha, what)
    node = {l: r[l] for l in D.BASE}
    for f, base in D.FINAL.items():
        node[f] = r[base]
        steps.append((f'{PREFIX}{VALUE[f]}', r[base], f'node {f} {VALUE[f]}: fork of {base} {VALUE[base]}'))
    for a, b in list(zip(D.LETTERS, D.LETTERS[1:])):
        steps.append((f'{PREFIX}{VALUE[a]}+{VALUE[b]}', node[a], f'edge {a}→{b}: fork of {a}, {VALUE[a]}+{VALUE[b]}={VALUE[a] + VALUE[b]}'))
    a, z = D.LETTERS[0], D.LETTERS[-1]
    steps.append((f'{PREFIX}{VALUE[z]}+1000', node[a], f'edge {a}→{z}: fork of {a} (as 1000), {VALUE[z]}+1000={VALUE[z] + 1000}'))
    return steps


def main():
    r = D.refs('origin')
    steps = plan(r)
    push = len(sys.argv) > 1 and sys.argv[1] == 'push'
    cells = ['# branches: the letters\' DAG on GitHub by fork and branch only; every line is one new branch at a commit already on the remote',
             '# branches at ' + time.strftime('%Y-%m-%dT%H:%M:%SZ', time.gmtime()) + ' UTC; no commit, no merge, no force, no delete; all under nasm/dag/']
    bad = 0
    for name, sha, what in steps:
        if name in r:
            state = 'there' if r[name] == sha else f'there at {r[name][:12]}, the letter moved on since; not moved'
        elif push:
            p = subprocess.run(['git', 'push', 'origin', f'{sha}:refs/heads/{name}'], capture_output=True, text=True)
            state = 'added' if p.returncode == 0 else 'not(added): ' + (p.stderr.strip().splitlines() or ['?'])[-1][:120]
            bad += p.returncode != 0
        else:
            state = 'to add'
        cells.append(f'branch {name}={sha[:12]}|{what}|{state}')
        print(cells[-1], flush=True)
    cells.append(f'held branches={len(steps)} planned|{sum(1 for c in cells if c.endswith(("|added", "|there")))} on the remote|faults {bad}')
    print(cells[-1])
    if push:
        with open(os.path.join(D.HERE, 'branches.cells'), 'w', encoding='utf-8', newline='\n') as f:
            f.write('\n'.join(cells) + '\n')
    return 1 if bad else 0


if __name__ == '__main__':
    raise SystemExit(main())
