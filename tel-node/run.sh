#!/usr/bin/env bash
# run.sh: the 22 routes through main.jl, one of them through main.x and Node.jl; results read from the end as assert.
set -u
cd "$(dirname "$0")"
OUT="${OUT:-$(mktemp -d)}"
JL=(julia --startup-file=no)
rc=0
: > "$OUT/namespace.json"
for l in א ב ג ד ה ו ז ח ט י כ ל מ נ ס ע פ צ ק ר ש ת; do
  "${JL[@]}" main.jl --route "tel:///$l" >> "$OUT/namespace.json" || rc=$?
done
echo "CHNK|run|main.jl|routes=22|exit=$rc"
"${JL[@]}" main.x --route tel:///א > "$OUT/node.json"; node=$?
echo "CHNK|run|main.x|Node.jl|exit=$node"
"${JL[@]}" main.jl --route tel:///x > /dev/null 2> "$OUT/unknown.txt"; unknown=$?
echo "CHNK|run|main.jl|tel:///x|$(sed 's/^[^A-Za-z]*//' "$OUT/unknown.txt")|exit=$unknown"

h() { "$1" < "$2" | cut -d' ' -f1; }
head -n "$(wc -l < "$OUT/node.json")" isolated.json > "$OUT/first.json"
end=0
same() {
  local a b x; a=$(h "$2" "$3"); b=$(h "$2" "$4"); x=0
  [ "$a" = "$b" ] && [ -s "$4" ] || x=1
  [ "$x" = 0 ] || end=1
  echo "CHNK|assert|$1|${2%sum}|$a$([ "$x" = 0 ] && echo == || echo !=)$b|exit=$x"
}
same node sha256sum "$OUT/first.json" "$OUT/node.json"
same node md5sum "$OUT/first.json" "$OUT/node.json"
same routes sha256sum isolated.json "$OUT/namespace.json"
same routes md5sum isolated.json "$OUT/namespace.json"
[ "$rc" = 0 ] && [ "$node" = 0 ] && [ "$unknown" = 1 ] || end=1
bash pair.sh || end=1
echo "CHNK|tel-node|exit=$end"
exit "$end"
