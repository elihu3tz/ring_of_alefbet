#!/bin/bash
# check.sh <git dir> <commit> <commit of agents/bus> <venv, python 3.13 with z3-solver and pyyaml>: each converted file against its source of 5a99b18, on the same input. exit 0 every one ==, 125 one !=.
set -uo pipefail
G=$1 R=$2 F=$3 P=$4/bin/python; S=5a99b18facc6a0bd8cd517838a6fdeed0c489d22; rc=0
b() { git --git-dir="$G" cat-file blob "$1"; }
eq() { local x y s='=='; x=$(sha256sum < "$2" | cut -c1-64) y=$(sha256sum < "$3" | cut -c1-64); { [ "$x" = "$y" ] && [ "$4" = "$5" ]; } || { s='!='; rc=125; }; echo "CHNK|converted|$1|sha256 of the output|$x|$s|$y|exit $4,$5"; }
for f in envelope-z3/{solve.py,ids.sh,inversion-envelope.cnf,clauses-32.cnf} join-z3/{join.js,run.sh} .github/workflows/els-{envelope,join}-z3.yml; do b "$S:$f" > "$(basename "$f")"; done
for f in envelope-z3/{solve.pyc,ids.shc,inversion-envelope.cff,clauses-32.cff} join-z3/{join.jl,run.shc} .github/workflows/els-{envelope-z3.ymlc,join-z3.pyaml}; do b "$R:$f" > "$(basename "$f")"; done
b "$F:files/chnk_branch.cnf" > chnk_branch.cnf; chmod 755 ids.shc run.shc
"$P" -I - <<'PY'
import hashlib, json, re, yaml
class Core(yaml.SafeLoader): pass
Core.yaml_implicit_resolvers = {k: [x for x in v if x[0] != 'tag:yaml.org,2002:bool'] for k, v in yaml.SafeLoader.yaml_implicit_resolvers.items()}
Core.add_implicit_resolver('tag:yaml.org,2002:bool', re.compile('^(?:true|false)$'), list('tf'))
load = lambda p: yaml.load(open(p, encoding='utf-8').read(), Loader=Core)
for n in ('inversion-envelope', 'clauses-32'): open(n + '.out', 'w').write(load(n + '.cff')['abstract'])
y = load('els-envelope-z3.ymlc'); src = y['SOURCE']['sha256']
head = ('.WRITING', 'ARCH', 'ROOT', 'ENV', 'IDENT', 'SOURCE', '.END')
dump = lambda p, d: open(p, 'w').write(json.dumps(d, ensure_ascii=False))
dump('ymlc.1', [load('els-envelope-z3.yml'), hashlib.sha256(open('els-envelope-z3.yml', 'rb').read()).hexdigest()]); dump('ymlc.2', [{k: v for k, v in y.items() if k not in head}, src])
dump('pyaml.1', load('els-join-z3.yml')); dump('pyaml.2', load('els-join-z3.pyaml'))
PY
eq inversion-envelope.cff inversion-envelope.cnf inversion-envelope.out 0 0; eq clauses-32.cff clauses-32.cnf clauses-32.out 0 0
eq els-envelope-z3.ymlc ymlc.1 ymlc.2 0 0; eq els-join-z3.pyaml pyaml.1 pyaml.2 0 0
two() { local n=$1 x=0 y=0; bash -c "$2" > "$n.1" 2> "$n.e1" || x=$?; bash -c "$3" > "$n.2" 2> "$n.e2" || y=$?; eq "$n" "$n.1" "$n.2" "$x" "$y"; }
export G S F V=$4 P
two solve.pyc '"$P" -I solve.py inversion-envelope.cnf clauses-32.cnf' '"$P" -I solve.pyc inversion-envelope.cnf clauses-32.cnf'
two ids.shc 'bash ids.sh "$G"' './ids.shc "$G"'
mkdir -p r1 r2; two run.shc 'cd r1; bash ../run.sh "$G" "$S" "$F" "$V"' 'cd r2; ../run.shc "$G" "$S" "$F" "$V"'
echo "CHNK|converted|$(node --version)|$(julia --version)"
two 'join.jl|els_elihu3tz_base85.cnf missing' 'node join.js' 'julia --startup-file=no join.jl'
echo 'p cnf 0 0' > els_elihu3tz_base85.cnf
two 'join.jl|stand-in p cnf 0 0' 'node join.js' 'julia --startup-file=no join.jl'
echo 'p cnf 1 2' > els_elihu3tz_base85.cnf
two 'join.jl|wrong count' 'node join.js' 'julia --startup-file=no join.jl'
echo "CHNK|converted|exit=$rc"; exit $rc
