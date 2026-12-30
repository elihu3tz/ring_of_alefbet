#!/bin/bash
# run.sh <repo dir> <older ymlc.pack> <out dir>: net.py, then every ring by plumbing/plumb.py cir and plumbing/kirchhoff.R as they stand (target 1 mA).
# exit 0: both solvers and Kirchhoff agree and the lines == cells.chnk; 125 one is !=. A ring that carries 0 mA says 125 on its own line; that is its answer.
set -uo pipefail; R=$1 O=$3; h=$(cd "$(dirname "$0")" && pwd -P); rc=0; mkdir -p "$O"
{ python3 "$h/net.py" "$h/manifest.json" "$R" "$2" "$O"; e=$?; echo "CHNK|net|exit=$e"; [ $e = 0 ] || exit $e
for r in pipeline whole.now whole.bound S3 T3; do d=$O/rings/$r
  ENVELOPE=$d/env OUT=$d python3 "$R/plumbing/plumb.py" cir --env els | sed "s/^CHNK|/CHNK|ring|$r|/"
  (cd "$d" && ngspice -b ring.els.cir > ngspice.log 2>&1); Rscript --vanilla "$R/plumbing/kirchhoff.R" "$d/ring.els.cir" "$d/ring.els.out" 1 > "$d/k"; e=$?
  sed "s/^CHNK|/CHNK|ring|$r|/" "$d/k"; echo "CHNK|ring|$r|exit=$e|communicated"
done; } | tee "$O/lines"
grep -v 'residue\|max_difference' "$O/lines" > "$O/cells"
grep -q '^CHNK|net|exit=0$' "$O/lines" || rc=125
if [ -f "$h/cells.chnk" ]; then for a in md5sum sha256sum; do x=$($a < "$h/cells.chnk" | cut -d' ' -f1) y=$($a < "$O/cells" | cut -d' ' -f1); [ "$x" = "$y" ] && q='==' || { q='!='; rc=125; }; echo "CHNK|feedback|cells|${a%sum}|$x$q$y"; done; fi
echo "CHNK|cir-1ma|simulation|exit=$rc"; exit $rc
