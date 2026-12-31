# run.sh <python 3.12> <out dir>: pi and 2pi in parallel from pi_2pi.pyc, 78..84 mos, all on and one closed; and ring.elogit; exit 0 when all of them meet, 125 when not
PY=$1; O=$2; D=$(cd "$(dirname "$0")" && pwd); mkdir -p "$O"; R=0
E=0; "$PY" -I "$D/elogit.py" write "$O/ring.elogit" && cmp -s "$O/ring.elogit" "$D/ring.elogit" && T='==' || { T='!='; R=125; }
"$PY" -I "$D/elogit.py" read "$D/ring.elogit" || { E=$?; R=125; }; echo "CHNK|elogit|ring.elogit|sha256=$(sha256sum < "$D/ring.elogit" | cut -c1-64)|$T|exit=$E"
"$PY" "$D/build.py" "$D/pi_2pi.py" "$O/built.pyc" && cmp -s "$O/built.pyc" "$D/pi_2pi.pyc" && S='==' || { S='!='; R=125; }
echo "CHNK|pyc|py -> pyc|$("$PY" -V)|md5=$(md5sum < "$D/pi_2pi.pyc" | cut -c1-32)|sha256=$(sha256sum < "$D/pi_2pi.pyc" | cut -c1-64)|$S"
for o in "" off; do for n in 78 79 80 81 82 83 84; do
  A=$O/pi.$n$o.chnk; B=$O/2pi.$n$o.chnk
  "$PY" -I "$D/pi_2pi.pyc" pi $n $o > "$A" & a=$!; "$PY" -I "$D/pi_2pi.pyc" 2pi $n $o > "$B" & b=$!
  X=0; wait $a || X=$?; Y=0; wait $b || Y=$?; grep -hv '^CHNK|write' "$A" "$B"
  Z=0; "$PY" -I "$D/pi_2pi.pyc" meet "$A" "$B" || Z=$?
  echo "CHNK|parallel|n=$n|joined=$((n-78))|${o:-on}|exit pi=$X|exit 2pi=$Y|exit meet=$Z"; [ "$X$Y$Z" = 000 ] || R=125
done; done
want=$([ "$(grep -hc '1mA ==' "$O"/pi.??.chnk "$O"/2pi.??.chnk | awk '{s+=$1} END {print s}')" = 14 ] && echo '==' || echo '!='); [ "$want" = '==' ] || R=125
echo "CHNK|pi-2pi|1mA in 14 of 14|$want|exit=$R"; exit $R
