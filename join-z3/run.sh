#!/bin/bash
# run.sh <git dir> <commit> <commit of agents/bus> <venv>: the owner's program of 2026-12-30T22:05:16Z (join.js, as he sent it) on the files that are here.
# 1. as it stands: els_elihu3tz_base85.cnf is not here, and the exit of node says so.
# 2. ours, not his: an empty "p cnf 0 0" stands in for that file, so that the other two parts, chnk_branch.cnf and the NAND of A, B and C, are joined and solved. It says nothing about the missing file.
set -uo pipefail
G=$1 R=$2 F=$3 V=$4; rc=0
b() { git --git-dir="$G" cat-file blob "$1"; }
b "$R:join-z3/join.js" > join.js; b "$R:envelope-z3/solve.py" > solve.py; b "$F:files/chnk_branch.cnf" > chnk_branch.cnf
echo "CHNK|join|node=$(node --version)|join.js|sha256=$(sha256sum < join.js | cut -c1-64)|chnk_branch.cnf|sha256=$(sha256sum < chnk_branch.cnf | cut -c1-64)"
e=0; node join.js > as-it-stands.cnf 2> err || e=$?
echo "CHNK|join|as it stands|node exit=$e|bytes=$(wc -c < as-it-stands.cnf)|$(grep -m 1 -o 'ENOENT[^,]*' err)|$(grep -m 1 -o "open '[^']*'" err)"
echo 'p cnf 0 0' > els_elihu3tz_base85.cnf
e=0; node join.js > joined.cnf || e=$?
echo "CHNK|join|stand-in p cnf 0 0|node exit=$e|$(grep -m 1 '^p cnf' joined.cnf)|$(grep '^c NAND_' joined.cnf | cut -c3- | tr '\n' '|')md5=$(md5sum < joined.cnf | cut -c1-32)|sha256=$(sha256sum < joined.cnf | cut -c1-64)"
"$V/bin/python" -I solve.py joined.cnf || rc=$?
echo "CHNK|join|exit=$rc"; exit $rc
