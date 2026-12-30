#!/bin/bash
# run.sh <git dir> <commit> <commit of agents/bus>: join.hs compiled by ghc against join.js on the same files: the missing file, an empty stand-in (ours), a wrong count, and CRLF. exit 0 every one ==, 125 one !=, 127 no ghc.
set -uo pipefail
G=$1 R=$2 F=$3; rc=0; b() { git --git-dir="$G" cat-file blob "$1"; }
export PATH="/usr/local/.ghcup/bin:$PATH"; command -v ghc > /dev/null || { echo "CHNK|join-ghc|ghc|exit=127"; exit 127; }
b "$R:join-ghc/join.hs" > join.hs; b "$R:join-z3/join.js" > join.js; b "$F:files/chnk_branch.cnf" > chnk_branch.cnf
e=0; ghc -v0 -Wall -O0 -outputdir o -o join.ghc join.hs || e=$?
echo "CHNK|join-ghc|ghc=$(ghc --numeric-version)|node=$(node --version)|join.hs|sha256=$(sha256sum < join.hs | cut -c1-64)|compile exit=$e"; [ $e = 0 ] || exit 125
t() { local x=0 y=0 s='=='; node join.js > 1 2> 1e || x=$?; ./join.ghc > 2 2> 2e || y=$?; { cmp -s 1 2 && [ $x = $y ]; } || { s='!='; rc=125; }
  echo "CHNK|join-ghc|$1|js exit=$x|ghc exit=$y|md5=$(md5sum < 1 | cut -c1-32)|$s|$(md5sum < 2 | cut -c1-32)|sha256=$(sha256sum < 1 | cut -c1-64)|$s|$(sha256sum < 2 | cut -c1-64)"; }
t 'els_elihu3tz_base85.cnf missing'
echo 'p cnf 0 0' > els_elihu3tz_base85.cnf; t 'stand-in p cnf 0 0'; grep -m 1 '^p cnf' 2
echo 'p cnf 1 2' > els_elihu3tz_base85.cnf; t 'wrong count'
printf 'c x\r\np cnf 2 2\r\n1 -2 0 2\r\n0\r\n' > els_elihu3tz_base85.cnf; t 'crlf'
echo "CHNK|join-ghc|exit=$rc"; exit $rc
