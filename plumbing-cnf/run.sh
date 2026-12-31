#!/bin/bash
# run.sh <git dir> <commit> <commit of agents/bus> <venv>: join.js with both of its files, chnk_branch.cnf and els_elihu3tz_base85.cnf (made by plumbing_cnf.py from stream/doc/plumbing.zlib.b85), then join.hs, z3, and the text read back.
# The source is the owner's answer; the bit order is Claude's reading, the one join.js uses. exit 0 every one ==, 125 one !=.
set -uo pipefail
G=$1 R=$2 F=$3 V=$4; rc=0; b() { git --git-dir="$G" cat-file blob "$1"; }; h() { sha256sum < "$1" | cut -c1-64; }
eq() { local s='=='; [ "$2" = "$3" ] || { s='!='; rc=125; }; echo "CHNK|plumbing-cnf|$1|$2|$s|$3"; }
b "$R:join-z3/join.js" > join.js; b "$R:join-ghc/join.hs" > join.hs; b "$R:envelope-z3/solve.py" > solve.py; b "$R:plumbing-cnf/plumbing_cnf.py" > plumbing_cnf.py
b "$R:stream/doc/plumbing.zlib.b85" > plumbing.zlib.b85; b "$R:plumbing-cnf/els_elihu3tz_base85.cnf" > els_elihu3tz_base85.cnf; b "$F:files/chnk_branch.cnf" > chnk_branch.cnf
python3 -I plumbing_cnf.py plumbing.zlib.b85 > again.cnf; eq 'els_elihu3tz_base85.cnf|made again from the source|sha256' "$(h els_elihu3tz_base85.cnf)" "$(h again.cnf)"
for f in chnk_branch.cnf els_elihu3tz_base85.cnf; do echo "CHNK|plumbing-cnf|$f|$(grep -m 1 '^p cnf' $f)|md5=$(md5sum < $f | cut -c1-32)|sha256=$(h $f)"; done
e=0; node join.js > joined.cnf || e=$?; eq 'join.js|exit' "$e" 0
echo "CHNK|plumbing-cnf|joined.cnf|$(grep -m 1 '^p cnf' joined.cnf)|md5=$(md5sum < joined.cnf | cut -c1-32)|sha256=$(h joined.cnf)"
export PATH="/usr/local/.ghcup/bin:$PATH"; e=0; ghc -v0 -O0 -outputdir o -o join.ghc join.hs && ./join.ghc > joined.ghc.cnf || e=$?; eq 'join.hs by ghc|exit' "$e" 0; eq 'join.hs by ghc against join.js|sha256' "$(h joined.ghc.cnf)" "$(h joined.cnf)"
python3 -I - <<'PY' || rc=125
import base64, hashlib, re, sys, zlib
t = open('joined.cnf').read(); o = int(re.search(r'^c SOURCE=els_elihu3tz_base85.cnf offset=(\d+)', t, re.M)[1]); src = open('plumbing.zlib.b85', 'rb').read().strip(); n = len(src) * 8
unit = {abs(k): k > 0 for k in (int(l.split()[0]) for l in t.splitlines() if re.fullmatch(r'-?\d+ 0', l))}
got = bytes(sum(unit[o + 8 * i + j + 1] << j for j in range(8)) for i in range(n // 8)); h = lambda x: hashlib.sha256(x).hexdigest()
ok = got == src; print('CHNK|plumbing-cnf|read back from joined.cnf|bytes=%d|sha256=%s|%s|%s' % (len(got), h(got), '==' if ok else '!=', h(src)))
r = zlib.decompress(base64.b85decode(got)); print('CHNK|plumbing-cnf|base85 and zlib open|bytes=%d|sha256=%s' % (len(r), h(r))); sys.exit(0 if ok else 1)
PY
"$V/bin/python" -I solve.py joined.cnf || rc=$?
echo "CHNK|plumbing-cnf|exit=$rc"; exit $rc
