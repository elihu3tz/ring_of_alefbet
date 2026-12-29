# owner 2026-12-29 01:07Z "חבר את התוצאות למוניטור יריות ובדוק התאמה": the fires of the idles (run 52391754012, attempts 1..3) and of the plumbing, each as console.log + OTLP on the els-telemetry monitor, then their match
# in: $IDLES (els/idles-fuses 2fbf8d7, folder idles-fuses). "write" as first word makes the isolated side.
set -u
cd "${GITHUB_WORKSPACE:-.}"; echo "CHNK|switch|surface|root=elihu3tz|$(git rev-parse --short HEAD)"
R=out/idles.results.chnk; mkdir -p out; : > $R; rc=0
for C in telemetry/console/52391754012.* telemetry/console/52{391423268,400850660,401017064,401473223,410419687,421234657,421520688,422085700,422103616}; do
  id=${C##*/}; O=out/console/$id; [ "${1:-}" = write ] && O=$C/isolated
  mkdir -p "$O"; python3 -I telemetry/log2console.py "$id" "$C/logs" "$O" || rc=125
  for f in console.log otlp-logs.json otlp-traces.json; do for h in md5 sha256; do echo "CHNK|feedback|$id|$f|${h/sha256/sha2}|$(${h}sum < "$C/isolated/$f" | cut -d' ' -f1)==$(${h}sum < "$O/$f" | cut -d' ' -f1)" >> $R; done; done
done
[ "${1:-}" = write ] && exit $rc
n=0; bad=0; while IFS='|' read -r _ _ i f h p; do n=$((n+1)); [ -n "${p%%==*}" ] && [ "${p%%==*}" = "${p##*==}" ] || { bad=$((bad+1)); rc=125; echo "CHNK|assert|$i|$f|$h|exit=125"; }; done < <(tac $R)
echo "CHNK|monitor|isolated==namespace|$n..1|==$((n-bad))|!=$bad"
printf 'python3 -I "%s" "%s" "%s" blobs\n' "$PWD/telemetry/idles_fire.py" "$PWD/telemetry/console" "$PWD/telemetry/idles-fire/fire.mos.cells" > out/match.sh
bash "$IDLES/ymlc.sh" out/match.sh | tee out/match.chnk; m=${PIPESTATUS[0]}; [ $m = 0 ] || rc=$m
echo "CHNK|idles-monitor|exit=$rc"; exit $rc
