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
# post.gate: opens when suffix.xof of the Julia output equals that of the JavaScript output. Only for outputs that are public here.
# Owner, 2026-12-29T00:41:41Z: "חיווט שתי המשימות בשער suffix.xof וpost.gate"; 01:07:47Z: "נסה ידנית להפוך את py לpyc, בלי לאמת אלא לבדוק בהמשך הרצה מה קורה עם השגיאה הזו".
# gate/post_gate.py of @elihu3tz is read as it is when it is there. Until then post_gate.pyc (unchecked hash) runs in its place, and its exit is communicated, not judged.
gate="${SRC:-}/gate/post_gate.py"; judged=1
if [ ! -f "$gate" ]; then
  python3 -I "$gate" 2>&1; echo "CHNK|post.gate|gate/post_gate.py|exit=$?|communicated"
  gate="$PWD/post_gate.pyc"; judged=0
fi
echo "CHNK|post.gate|source=$(basename "$gate")|$(python3 -V)|blob=$(git hash-object --no-filters "$gate")"
for p in "node $OUT/node.json $OUT/first.json" "routes $OUT/namespace.json isolated.json"; do
  set -- $p
  python3 -I "$gate" CHNK main.x "$2" "$3" 2>&1; x=$?
  echo "CHNK|post.gate|$1|exit=$x$([ $judged = 1 ] || echo '|communicated')"
  [ "$x" = 0 ] || [ $judged = 0 ] || end=1
done
echo "CHNK|tel-node|exit=$end"
exit "$end"
