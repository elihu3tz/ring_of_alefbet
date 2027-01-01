#!/bin/bash
# fire.sh <state dir> <run id.attempt> [points.json]: the job flip of plumbing-hourly.yml. The shot flips gitignore/githistory, mos/fet flips beside it, dual.py checks that the two are one. exit 0, or 125.
D=$(cd "$(dirname "$0")" && pwd); S=$1; rc=0
if [ ! -d "$S/ignore" ] && [ -n "$GITHUB_REPOSITORY" ]; then   # the cache is empty: the newest artifact, if there is one
  A=$(gh api "repos/$GITHUB_REPOSITORY/actions/artifacts?name=flip&per_page=1" -q '.artifacts[0]|select(.expired==false)|.id' 2>/dev/null)
  if [ -n "$A" ]; then Z=$(mktemp); gh api "repos/$GITHUB_REPOSITORY/actions/artifacts/$A/zip" > "$Z" 2>/dev/null && mkdir -p "$S" && python3 -m zipfile -e "$Z" "$S"; echo "CHNK|flip|the cache is empty|artifact $A|exit=$?"; rm -f "$Z"; else echo "CHNK|flip|no cache and no artifact, the chain starts from 123eda2e"; fi
fi
python3 -B "$D/flip.py" els "$S" "$2" $3 || rc=125
if ls "$S"/ignore/*.b85 > /dev/null 2>&1; then python3 -B "$D/dual.py" "$S/ignore" "$S/mosfet" || rc=125; fi
echo "CHNK|flip|fire=$2|exit=$rc"; exit $rc
