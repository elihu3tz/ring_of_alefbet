#!/bin/bash
# feedback: isolated input against namespace output, md5 and sha2 per file; read from the end as assert.
# usage: feedback.sh <namespace out dir> <file>...
set -u
out=$1; shift
r="$RUNNER_TEMP/feedback.chnk"; : > "$r"
for f in "$@"; do
  for h in md5 sha256; do
    n=${h/sha256/sha2}
    i=$(${h}sum < "els-sch/isolated/$f" | cut -d' ' -f1); o=$(${h}sum < "$out/$f" | cut -d' ' -f1)
    echo "CHNK|feedback|$f|$n|$i==$o" >> "$r"
  done
done
cat "$r"; echo "--- assert, end to start"
rc=0
while IFS='|' read -r _ _ f n p; do
  [ -n "${p%%==*}" ] && [ "${p%%==*}" = "${p##*==}" ]; e=$?; [ $e = 0 ] || rc=1
  echo "CHNK|assert|$f|$n|exit=$e"
done < <(tac "$r")
echo "CHNK|feedback|exit=$rc"; exit $rc
