#!/usr/bin/env bash
# run.sh OUT -- the whole order on gitnote.txt; each case is compared with the exit it has to give. exit 0 all ==, 125 one is !=
set -uo pipefail; h=$(cd "$(dirname "$0")" && pwd); n=$h/gitnote.txt; bad=0
say(){ [ "$2" = "$3" ] && e='==' || { e='!='; bad=125; }; echo "CHNK|run|$1|exit=$2|expected=$3|$e"; }
for c in ok:0 sha2:0 note:0 gone:125; do r=0; bash "$h/order.sh" "$n" "${c%:*}" || r=$?; say "order ${c%:*}" "$r" "${c#*:}"; done
r=0; python3 -I "$h/phase.py" "$n" || r=$?; say phase "$r" 0
r=0; python3 -I "$h/ratio.py" "$n" || r=$?; say ratio "$r" 0
r=0; python3 -I "$h/bit15.py" "$n" && echo "CHNK|bit15|root=\$elihu3tz|env=\$els" || r=$?; say bit15 "$r" 0
r=0; python3 -I "$h/pack.py" -t "$n" || r=$?; say pack "$r" 0
r=0; python3 -I "$h/status_tar.py" "$n" "$1" || r=$?; say status_tar "$r" 0
for f in gitnote.txt order.sh ways.py phase.py ratio.py bit15.py pack.py status_tar.py run.sh; do echo "CHNK|file|$f|md5=$(md5sum < "$h/$f" | cut -c1-32)|sha2=$(sha256sum < "$h/$f" | cut -c1-64)"; done
echo "CHNK|run|exit=$bad"; exit $bad
