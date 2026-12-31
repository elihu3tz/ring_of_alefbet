#!/usr/bin/env bash
# run.sh <git dir> <commit>: the .ghc archives of the namespace opened, and the .shc they hold run, each beside its own .cghc source.
# Owner, 2026-12-31T00:12:39Z: "הרץ ghc על shc", with his mod 3 inversion program (ghc-shc/inv.py, his code unchanged).
# A .ghc here is a ustar archive, as chunkic.ghc and els-ghc-pyc/compare.ghc are: the .shc, the .cghc and the .pyc of one piece of work in one file.
# compare.ghc holds shared.shc, els.shc and ymlc.shc, the three binaries of his manifest of 2026-12-30T23:43:21Z, so they are read here from the namespace itself.
# Read only: nothing is written back to any branch, and nothing is rebuilt.
set -uo pipefail
G=$1 R=$2; W=$PWD; rc=0
b() { git --git-dir="$G" cat-file blob "$R:$1"; }
get() { mkdir -p "$(dirname "$1")"; b "$1" > "$1"; }
say() { echo "CHNK|ghc|$1|exit=$2"; [ "$2" = 0 ] || rc=125; }
eq() { if [ "$1" = "$2" ]; then echo "CHNK|ghc|$3|=="; else echo "CHNK|ghc|$3|!="; rc=125; fi; }

for f in chunkic.ghc chunkic.shc chunkic.sh els-ghc-pyc/compare.ghc ghc-shc/inv.py ghc-shc/Main.hs ghc-shc/pulses.txt; do get "$f"; done
mkdir -p a/chunkic a/compare
tar -xf chunkic.ghc -C a/chunkic; tar -xf els-ghc-pyc/compare.ghc -C a/compare
for d in chunkic compare; do echo "CHNK|ghc|$d.ghc|$(ls a/$d | tr '\n' ',')|$(stat -c%s "$([ $d = chunkic ] && echo chunkic.ghc || echo els-ghc-pyc/compare.ghc)") bytes"; done
chmod 755 a/chunkic/*.shc a/compare/*.shc

# the .shc that chunkic.ghc holds, against the one at its path in the namespace
eq "$(sha256sum < a/chunkic/chunkic.shc)" "$(sha256sum < chunkic.shc)" "chunkic.ghc|chunkic.shc|archive,path"
o=$(docker run --rm -v "$W/a/chunkic:/c" -w /c debian:stable-slim sh -c 'for i in $(seq 0 15); do ./chunkic.shc $i || exit 2; done' 2>&1); e=$?
say "chunkic.ghc|chunkic.shc|0..15|debian:stable-slim" $e
echo "CHNK|ghc|chunkic.shc|BOOL=$(printf '%s\n' "$o" | sed -n 's/^BOOL=//p' | tr -d '\n')"
echo "CHNK|ghc|chunkic.ghc|chunkic.pyc|$(python3 -I -c 'import sys;sys.path.insert(0,"a/chunkic");import chunkic as k;print("TRUTH_LUT="+"".join(str(k.boolean(i)) for i in range(16)))' 2>&1 | tail -1)"

# the three of compare.ghc: each .shc beside its own .cghc, in tcsh
for f in shared els ymlc; do
  o=$(cd a/compare && "./$f.shc" 2>&1); e=$?
  p=$(cd a/compare && tcsh -f "./$f.cghc" 2>&1); q=$?
  say "compare.ghc|$f.shc" $e; eq "$o" "$p" "compare.ghc|$f.shc,$f.cghc|output"
  echo "CHNK|ghc|compare.ghc|$f|shc=$(stat -c%s a/compare/$f.shc)|cghc=$(stat -c%s a/compare/$f.cghc)|tcsh exit=$q|CHNK lines=$(printf '%s\n' "$o" | grep -c '^CHNK')"
done
echo "CHNK|ghc|compare.ghc|ymlc.cghc|pack sha256=$(sed -n 's/.*ymlc.pack|sha256=\([0-9a-f]\{8\}\).*/\1/p' a/compare/ymlc.cghc | head -1)|head=$(sed -n 's/.*|head=\([0-9a-f]\{7\}\).*/\1/p' a/compare/ymlc.cghc | head -1)"

# his Main.hs, built with the ghc of the runner, and his python program on the same two lists of pulses
ghc --version | sed 's/^/CHNK|ghc|version|/'
(cd ghc-shc && ghc -v0 -O0 -o "$W/main.ghc.bin" Main.hs); say "ghc-shc/Main.hs|built" $?
o=$(./main.ghc.bin); e=$?; say "ghc-shc/Main.hs|run" $e; printf '%s\n' "$o" | sed 's/^CHNK|/CHNK|ghc|/; t; s/^/CHNK|ghc|hs|/'
python3 -I ghc-shc/inv.py pulses-b-a pulses ghc-shc/pulses.txt | sed 's/^/CHNK|inv|pulses|/'

# his program on the bytes of the .shc: the archive against the path, and the three of compare.ghc against each other
python3 -I ghc-shc/inv.py chunkic.shc a/chunkic/chunkic.shc chunkic.shc | sed 's/^/CHNK|inv|chunkic|/'
for p in "shared els" "els ymlc" "shared ymlc"; do set -- $p
  python3 -I ghc-shc/inv.py "$1,$2" "a/compare/$1.shc" "a/compare/$2.shc" | sed "s|^|CHNK\|inv\|$1,$2\||"
done
echo "CHNK|ghc|exit=$rc"; exit $rc
