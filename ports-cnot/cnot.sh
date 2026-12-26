# ports-cnot: owner 2026-12-26 14:55 "חבר 404 ו444 לפורטים 443 403"
# his pair (Dec 24 05:36): {"root": "@elihu3tz", "reason": "GitHub HTTP 404", "state": "444", "execution": "re"}
# his gate (Dec 25 00:44): "לא / בCNOT תואם"
# his CNOT (ring-of-ma DELTA/MA-CTX-REG-004.reg): "CNOT(control,target): (a,b)→(a,b XOR a)"
# control a = 404 XOR 444 (his reason XOR his state); targets b = 404 444 443 403
set -u
. mos-wrap/switch.sh
out=ports-cnot/out; mkdir -p "$out"
cnot() { echo "$1 $(( $2 ^ $1 ))"; }
dive ports-cnot
a=$(( 404 ^ 444 ))
{
echo "CHNK|cnot|control|404^444=$a"
for b in 404 444 443 403; do set -- $(cnot $a $b); echo "CHNK|cnot|($a,$b)->($1,$2)"; done
} > "$ROOT_NS/$out/connect.wrap"
surface
cat "$out/connect.wrap"
nb=$(git hash-object -w "$out/connect.wrap")
ib=$(git hash-object ports-cnot/isolated/connect.wrap)
im=$(md5sum <ports-cnot/isolated/connect.wrap|cut -c1-32); is=$(sha256sum <ports-cnot/isolated/connect.wrap|cut -c1-64)
nm=$(md5sum <"$out/connect.wrap"|cut -c1-32);              ns=$(sha256sum <"$out/connect.wrap"|cut -c1-64)
redive
surface
{
echo "CHNK|input|isolated|blob=$ib|md5=$im|sha2=$is"
echo "CHNK|output|namespace|blob=$nb|md5=$nm|sha2=$ns"
echo "CHNK|feedback|md5|$im==$nm"
echo "CHNK|feedback|sha2|$is==$ns"
} > "$out/results.chnk"
cat "$out/results.chnk"
echo "--- assert, end to start"
rc=0
while IFS='|' read -r _ kind what rest; do
  case "$kind" in
    feedback) l=${rest%%==*}; r=${rest##*==}; [ "$l" = "$r" ] && e=0 || { e=125; rc=125; }; echo "CHNK|assert|$what|exit=$e";;
    *) echo "CHNK|assert|$kind|$what|read";;
  esac
done < <(tac "$out/results.chnk")
echo "CHNK|ports-cnot|exit=$rc"; exit $rc
