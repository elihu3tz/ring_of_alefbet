# wrap the three neighbour mos in the namespace, in git tree order, into one gitblob
set -u
. mos-wrap/switch.sh
out=mos-wrap/out; mkdir -p "$out"
dive mount-links
names=$(git ls-tree --name-only HEAD | grep -E '^(els\.mos|els\.mos\.fet|mos\.fet\.mos)$')
for n in $names; do echo "CHNK|mos|$n|blob=$(git hash-object "$n")|md5=$(md5sum <"$n"|cut -c1-32)|sha2=$(sha256sum <"$n"|cut -c1-64)"; done
cat $names > "$ROOT_NS/$out/mos3.wrap"
surface
nb=$(git hash-object -w "$out/mos3.wrap")
ib=$(git hash-object mos-wrap/isolated/mos3.wrap)
im=$(md5sum <mos-wrap/isolated/mos3.wrap|cut -c1-32); is=$(sha256sum <mos-wrap/isolated/mos3.wrap|cut -c1-64)
nm=$(md5sum <"$out/mos3.wrap"|cut -c1-32);            ns=$(sha256sum <"$out/mos3.wrap"|cut -c1-64)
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
echo "CHNK|wrap|exit=$rc"; exit $rc
