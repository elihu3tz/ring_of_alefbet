#!/usr/bin/env bash
# run.sh OUT -- the whole order on gitnote.txt; each case is compared with the exit it has to give. exit 0 all ==, 125 one is !=
set -uo pipefail; h=$(cd "$(dirname "$0")" && pwd); n=$h/gitnote.txt; bad=0
say(){ [ "$2" = "$3" ] && e='==' || { e='!='; bad=125; }; echo "CHNK|run|$1|exit=$2|expected=$3|$e"; }
for c in ok:0 sha2:0 note:0 gone:125; do r=0; bash "$h/order.sh" "$n" "${c%:*}" || r=$?; say "order ${c%:*}" "$r" "${c#*:}"; done
r=0; python3 -I "$h/phase.py" "$n" || r=$?; say phase "$r" 0
r=0; python3 -I "$h/ratio.py" "$n" || r=$?; say ratio "$r" 0
r=0; python3 -I "$h/bit15.py" "$n" && echo "CHNK|bit15|root=\$elihu3tz|env=\$els" || r=$?; say bit15 "$r" 0
r=0; python3 -I "$h/pack.py" -t "$n" || r=$?; say pack "$r" 0
p=""; r=0; for k in $(seq 0 23); do for want in 0 125; do NOW=$((k * 1800)) bash "$h/exit.sh" bash -c "exit $want" > "$1.exit" || [ $? = $want ] || r=125; grep -q "status=$want|255-.status=$((255 - want))|pi=$((k % 2))$" "$1.exit" || r=125; done; p=$p$(sed 's/.*pi=//' "$1.exit"); done; rm -f "$1.exit"
echo "CHNK|exit|24 pi cycles|\$status 0 stays 0, 125 stays 125|pi=$p"; say 'exit=$status' "$r" 0
r=0; bash "$h/gate_line.sh" "$h/suffix.line" || r=$?; say "suffix.xof" "$r" 0
r=0; sed 's/|shake128|ce/|shake128|ec/' "$h/suffix.line" > "$1.line"; bash "$h/gate_line.sh" "$1.line" || r=$?; say "suffix.xof two digits swapped" "$r" 125; rm -f "$1.line"
r=0; python3 -I "$h/status_tar.py" "$n" "$1" || r=$?; say status_tar "$r" 0
for f in gitnote.txt order.sh ways.py phase.py ratio.py bit15.py pack.py status_tar.py exit.sh two_sides.py gate_line.sh suffix.blob suffix.line run.sh; do echo "CHNK|file|$f|md5=$(md5sum < "$h/$f" | cut -c1-32)|sha2=$(sha256sum < "$h/$f" | cut -c1-64)"; done
echo "CHNK|run|exit=$bad"; exit $bad
