#!/bin/bash
# run.sh <ident24 dir> <ih.toml>: the check at 24, the diffs 22 to 24, their sha256 in two frames, and the link beside them.
set -euo pipefail
d=$1 t=$2; o=$PWD/out; mkdir -p "$o" "$o/again"; s() { sha256sum < "$1" | cut -c1-64; }
python3 -I "$d/check.py" "$t" 22 | tail -1
rc=0; python3 -I "$d/check.py" "$t" 24 | tee "$o/check" || rc=$?; test "$rc" = 125
python3 -I "$d/check.py" "$t" 22 24 > "$o/diffs"; cat "$o/diffs"
python3 -I "$d/frames.py" "$o/diffs" "$o"; python3 -I "$d/frames.py" "$o/diffs" "$o/again"
for f in cghc pyc; do cmp "$o/diffs.$f" "$o/again/diffs.$f"; done
tcsh -f "$o/diffs.cghc" > "$o/c"; python3 -I "$o/diffs.pyc" > "$o/p"; cmp "$o/diffs" "$o/c"; cmp "$o/diffs" "$o/p"
{ echo "CHNK|diffs|payload|ident=2|sha256=$(s "$o/diffs")|c marshal==|pyc=="
  echo "CHNK|diffs|c marshal|diffs.cghc|ident=2|sha256=$(s "$o/diffs.cghc")"
  echo "CHNK|diffs|CPython marshal|diffs.pyc|$(python3 -I -c 'import sys; print(sys.implementation.cache_tag)')|ident=2|sha256=$(s "$o/diffs.pyc")"
  sed "s/{c}/$(s "$o/diffs.cghc")/; s/{pyc}/$(s "$o/diffs.pyc")/" "$d/ssh.link"; } | tee "$o/sums"
echo "CHNK|ident24|exit=$rc|diffs exit=0"
echo "B64|pyc|$(base64 -w0 < "$o/diffs.pyc")"
