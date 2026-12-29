#!/bin/bash
# feedback: isolated input against namespace output, md5 and sha2 per file; read from the end as assert.
# usage: feedback.sh <namespace out dir> <file>...   returned: 0 ==, 125 !=, 2 a file is missing or empty (chnk-handshake.mlc)
set -u
out=$1; shift
r="$RUNNER_TEMP/feedback.chnk"; : > "$r"
for f in "$@"; do
  for h in md5 sha256; do
    n=${h/sha256/sha2}; i=; o=
    [ -s "els-sch/isolated/$f" ] && i=$(${h}sum < "els-sch/isolated/$f" | cut -d' ' -f1)
    [ -s "$out/$f" ] && o=$(${h}sum < "$out/$f" | cut -d' ' -f1)
    echo "CHNK|feedback|$f|$n|$i==$o" >> "$r"
  done
done
cat "$r"; echo "--- assert, end to start"
rc=0
while IFS='|' read -r _ _ f n p; do
  a=${p%%==*} b=${p##*==}
  if [ -z "$a" ] || [ -z "$b" ]; then e=2; elif [ "$a" = "$b" ]; then e=0; else e=125; fi
  [ $e = 0 ] || [ $rc = 125 ] || rc=$e
  echo "CHNK|assert|$f|$n|returned=$e|other=$((255 - e))"
done < <(tac "$r")
echo "CHNK|feedback|returned=$rc|other=$((255 - rc))|exit=$rc"; exit $rc
