#!/bin/bash
# run.sh <ymlc.sh> <dir of mod3_inversion.py> <out dir>: exits.py, and its lines held against cells.chnk in md5 and sha2. exit 0 every line ==, 125 one is !=.
set -uo pipefail; h=$(cd "$(dirname "$0")" && pwd -P) O=$3; mkdir -p "$O"
python3 "$h/exits.py" "$1" "$2" | tee "$O/cells"; rc=${PIPESTATUS[0]}
for a in md5sum sha256sum; do x=$($a < "$h/cells.chnk" | cut -d' ' -f1) y=$($a < "$O/cells" | cut -d' ' -f1); [ "$x" = "$y" ] && q='==' || { q='!='; rc=125; }; echo "CHNK|feedback|cells|${a%sum}|$x$q$y"; done
echo "CHNK|mod3-exit|feedback|exit=$rc"; exit $rc
