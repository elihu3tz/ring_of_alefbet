#!/bin/bash
# run.sh NAME STORE OUT: both branches of the order; each case is compared with the exit it has to give. exit 0 all ==, 125 one is !=
set -uo pipefail; h=$(cd "$(dirname "$0")" && pwd); bad=0; e=$(mktemp -d); git init -q --bare "$e"
while read -r p a _; do [ "$p" = gitnote ] || [ "$p" = sha256 ] || git -C "$2" cat-file blob "$a" | git -C "$e" hash-object -w --stdin > /dev/null; done < "$h/$1/record"   # a store without the gitnote
for c in ok:0 sha3:0 note:0 gone:125; do k=${c%:*} s=$2; [ $k = gone ] && s=$e; r=0; bash "$h/chain.sh" "$1" "$s" "$3/$k" $k || r=$?
  [ $r = "${c#*:}" ] && q='==' || { q='!='; bad=125; }; echo "CHNK|join|case $k|exit=$r$q${c#*:}"; done
echo "CHNK|join|$1|exit=$bad"; exit $bad
