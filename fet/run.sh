#!/usr/bin/env bash
# One run of fet-blob-xof.tcsh per letter. Owner, 2026-12-28: "כבר קיימים קישורים בגיטהאב", then "מזהי Wikidata של האותיות".
# usage: run.sh <fet dir> <exp710 dir> ; cwd = a checkout of @elihu3tz, whose HEAD gives the blobs. Read-only.
set -u -o pipefail
fet=$1 exp=$2 n=0 bad=0
echo "CHNK|HEAD|$(git rev-parse HEAD)|blobs=$(git ls-tree -r HEAD | awk '$2=="blob"{print $3}' | sort -u | wc -l)"
while IFS='|' read -r letter place; do
  q=$(awk -F, -v p="$place" '$1==p{sub(/\r$/,"",$NF); print $NF}' "$exp/settlements.csv")
  uri="https://www.wikidata.org/wiki/$q"
  echo "CHNK|run|$letter|$place|$q"
  rc=0; printf '%s\n' "$uri" | tcsh -f "$fet/fet-blob-xof.tcsh" || rc=$?
  echo "CHNK|exit|$letter|$rc"
  n=$((n+1)); [ "$rc" = 0 ] || bad=$((bad+1))
done < <(sed -nE 's/.*idle ([^ ,]+), inode [0-9A-F]{2}\): ([^(]+) \(.*/\1|\2/p' "$exp/launch.md")
echo "CHNK|total|runs=$n|nonzero=$bad"
[ "$n" = 22 ] && [ "$bad" = 0 ]
