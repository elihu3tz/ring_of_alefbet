"""dag/make_gits_dag.py — one DAG over every git ref of the repository (all namespaces, not only branches).

Reads commits only (fetch --filter=tree:0: no file is opened). Writes dag/gits.dag.cells and dag/gits.dot.
  node  = a commit that is the tip of at least one ref (several refs on one commit are one node)
  edge  = tip A -> tip B when A is an ancestor of B and no other tip lies between them on that path
  root  = a commit with no parent; a tip with no tip below it hangs from its root(s)
Refs that point to a blob (not a commit) have no ancestry: listed apart, outside the DAG.
Usage: git fetch --filter=tree:0 origin '+refs/*:refs/all/*' ; python3 dag/make_gits_dag.py
"""
import collections
import subprocess
import sys


def git(*a):
    return subprocess.run(["git", *a], capture_output=True, text=True, check=True).stdout.splitlines()


refs = collections.defaultdict(list)   # commit -> [ref names]
blobs = []
for line in git("for-each-ref", "refs/all", "--format=%(objectname) %(objecttype) %(refname)"):
    sha, typ, name = line.split(" ", 2)
    name = name[len("refs/all/"):]
    (refs[sha].append(name) if typ == "commit" else blobs.append((name, typ, sha)))

parents = {}
for line in git("rev-list", "--parents", "--glob=refs/all/*"):
    p = line.split()
    parents[p[0]] = p[1:]
tips = set(refs)
roots = sorted(c for c, ps in parents.items() if not ps)

# nearest tips below each tip: walk down, stop at the first tip on each path
below = {}
tip_roots = {}
for t in tips:
    seen, stack, near, rts = set(), list(parents.get(t, [])), set(), set()
    if not parents.get(t):
        rts.add(t)
    while stack:
        c = stack.pop()
        if c in seen:
            continue
        seen.add(c)
        if c in tips:
            near.add(c)
            continue
        ps = parents.get(c, [])
        if not ps:
            rts.add(c)
        stack.extend(ps)
    below[t], tip_roots[t] = near, rts

# transitive reduction among tips: drop A->T when another near tip of T already has A below it
anc_cache = {}
def ancestors(t):
    if t not in anc_cache:
        out, stack = set(), list(below[t])
        while stack:
            c = stack.pop()
            if c not in out:
                out.add(c)
                stack.extend(below[c])
        anc_cache[t] = out
    return anc_cache[t]

sys.setrecursionlimit(10000)
edges = []
for t in tips:
    near = below[t]
    for a in near:
        if not any(a in ancestors(b) for b in near if b != a):
            edges.append((a, t))
edges.sort()

def label(sha):
    names = sorted(refs[sha])
    return names[0] + (" (+%d)" % (len(names) - 1) if len(names) > 1 else "")

ns = collections.Counter(n.split("/")[1] if n.startswith("refs/") else n.split("/")[0] for ns_ in refs.values() for n in ns_)
indeg = collections.Counter(b for _, b in edges)
outdeg = collections.Counter(a for a, _ in edges)
merges = sum(1 for ps in parents.values() if len(ps) > 1)
# components by root sets
comp = collections.Counter(frozenset(tip_roots[t] | {r for a in ancestors(t) for r in tip_roots[a]}) for t in tips)

with open("dag/gits.dag.cells", "w", encoding="utf-8") as f:
    w = lambda s: f.write(s + "\n")
    w("# dag/gits.dag.cells — one DAG over every ref of elihu3tz/ring_of_alefbet; written by dag/make_gits_dag.py, commits only, no file opened")
    w("held refs=%d on a commit, %d on a blob|namespaces: %s" % (sum(len(v) for v in refs.values()), len(blobs), ", ".join("%s %d" % kv for kv in sorted(ns.items()))))
    w("held commits=%d reachable|merge commits %d|roots %d: %s" % (len(parents), merges, len(roots), " ".join(r[:7] for r in roots)))
    w("held nodes=%d tips (distinct commits that carry a ref)|edges %d|tips with nothing above them (leaves) %d|tips with no tip below them %d"
      % (len(tips), len(edges), sum(1 for t in tips if not outdeg[t]), sum(1 for t in tips if not below[t])))
    w("held root sets=%d: %s" % (len(comp), "; ".join("{%s} %d tips" % (",".join(sorted(r[:7] for r in k)), v) for k, v in comp.most_common())))
    w("# node|<commit 7>|<how many refs>|<the refs>|<roots it descends from>")
    for t in sorted(tips, key=lambda s: sorted(refs[s])[0]):
        rs = tip_roots[t] | {r for a in ancestors(t) for r in tip_roots[a]}
        w("node|%s|%d|%s|%s" % (t[:7], len(refs[t]), " ".join(sorted(refs[t])), ",".join(sorted(r[:7] for r in rs))))
    w("# edge|<from 7>|<to 7>|<from ref> -> <to ref>")
    for a, b in edges:
        w("edge|%s|%s|%s -> %s" % (a[:7], b[:7], label(a), label(b)))
    w("# blob refs, outside the DAG: <ref>|<type>|<object 7>")
    for name, typ, sha in sorted(blobs):
        w("blob|%s|%s|%s" % (name, typ, sha[:7]))

with open("dag/gits.dot", "w", encoding="utf-8") as f:
    f.write("digraph gits {\n  rankdir=BT; node [shape=box, fontsize=9];\n")
    for r in roots:
        f.write('  "%s" [label="root %s", shape=ellipse];\n' % (r[:7], r[:7]))
    for t in sorted(tips):
        f.write('  "%s" [label="%s\\n%s"];\n' % (t[:7], label(t).replace('"', "'"), t[:7]))
    for t in sorted(tips):
        if not below[t]:
            for r in sorted(tip_roots[t]):
                if r != t:
                    f.write('  "%s" -> "%s" [style=dashed];\n' % (r[:7], t[:7]))
    for a, b in edges:
        f.write('  "%s" -> "%s";\n' % (a[:7], b[:7]))
    f.write("}\n")
print(open("dag/gits.dag.cells", encoding="utf-8").read().split("# node|")[0])
