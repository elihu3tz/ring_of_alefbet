# owner 2026-12-28 23:45 "חבר למוניטור plumbing" (the monitor of 22:24: "הפוך לוג לפורמט consol.log המחובר למוניטור הטלמטריה"): plumbing hourly run 52391423268 as console.log + OTLP, in the namespace
set -u
ROOT_NS="$GITHUB_WORKSPACE"; cd "$ROOT_NS"; echo "CHNK|switch|surface|root=elihu3tz|$(git rev-parse --short HEAD)"
C=telemetry/console/52391423268; O=out/console; mkdir -p "$O"
e=0; python3 -I telemetry/log2console.py 52391423268 "$C/logs" "$O" || e=$?; echo "CHNK|console|log2console.py|exit=$e"
echo "--- console.log"; cat "$O/console.log"; echo "--- end console.log"
R=out/console.results.chnk; : > $R
for f in console.log otlp-logs.json otlp-traces.json; do for h in md5 sha256; do n=${h/sha256/sha2}; i=$(${h}sum < "$C/isolated/$f" | cut -d' ' -f1); o=$(${h}sum < "$O/$f" | cut -d' ' -f1); echo "CHNK|feedback|$f|$n|$i==$o" >> $R; done; done
cat $R; echo "--- assert, end to start"; rc=0
while IFS='|' read -r _ _ f n p; do [ -n "${p%%==*}" ] && [ "${p%%==*}" = "${p##*==}" ]; x=$?; [ $x = 0 ] || rc=1; echo "CHNK|assert|$f|$n|exit=$x"; done < <(tac $R)
echo "CHNK|console-log|exit=$rc"; exit $rc
