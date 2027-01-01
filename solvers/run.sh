#!/bin/bash
# run.sh: the owner's lines of 2026-12-30T20:12:56Z (solvers/owner.txt, as he sent them), run one after the other; nothing is installed.
# $els has no value in the namespace shell and the lines after it are Python: here it is python3. $PWL has no value: the line is said, not run.
# Every exit is said as it is. exit: 0 the lines were run.
set -uo pipefail
els=python3
echo "CHNK|solvers|root=$ROOT|env=$ENV|PWL=${PWL-NOT(set)}|els=$els|$($els -c 'import sys; print("python=" + sys.version.split()[0])')"
e=0; ls -l chnk_branch.cnf els_elihu3tz_base85.cnf || e=$?; echo "CHNK|solvers|ls|exit=$e"
for s in kissat cadical minisat glucose picosat cryptominisat5 z3; do command -v "$s" || true; done > found; cat found
echo "CHNK|solvers|command -v|found=$(wc -l < found)/7"; rm -f found
e=0; $els - <<'PYC' || e=$?
import importlib.util

for m in ('pysat','pycosat','z3','sympy'):

 print(m, bool(importlib.util.find_spec(m)))

PYC
echo "CHNK|solvers|modules|exit=$e"
