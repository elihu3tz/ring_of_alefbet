#!/bin/bash
# run.sh <repo dir> <older ymlc.pack> <out dir>: net64.py, and its lines held against cells.chnk in md5 and sha2. exit 0 every line ==, 125 one is !=.
set -uo pipefail; R=$1 O=$3; h=$(cd "$(dirname "$0")" && pwd -P); mkdir -p "$O"
python3 "$h/net64.py" "$R/cir-1ma/manifest.json" "$R" "$2" "$O" | tee "$O/lines"; rc=${PIPESTATUS[0]}
grep -v residue "$O/lines" > "$O/cells"
for a in md5sum sha256sum; do x=$($a < "$h/cells.chnk" | cut -d' ' -f1) y=$($a < "$O/cells" | cut -d' ' -f1); [ "$x" = "$y" ] && q='==' || { q='!='; rc=125; }; echo "CHNK|feedback|cells|${a%sum}|$x$q$y"; done
echo "CHNK|cir-1ma-64|simulation|exit=$rc"; exit $rc
