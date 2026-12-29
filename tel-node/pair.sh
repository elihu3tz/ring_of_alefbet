#!/usr/bin/env bash
# pair.sh: tel-node/.gitignore turns into tel-node/.githistory by the gate. g = a rule matches the path, r = the path is in the repository.
# By ledger/.gitignore and ledger/.githistory: "XOR or AND works -> githistory"; XOR|10|PARALLEL, AND|11|POSSIBLE. XNOR is printed beside.
# The rows made here must equal the rows of .githistory, by md5 and sha2, read from the end. Writes nothing to the repository.
set -u
cd "$(dirname "$0")" || exit 2
new=$(mktemp); old=$(mktemp)
while IFS= read -r p; do
  p=${p#/}
  git check-ignore -q --no-index "$p" && g=1 || g=0
  [ -n "$(git ls-files -- "$p")" ] && r=1 || r=0
  x=$((g ^ r)); a=$((g & r))
  if [ $x = 1 ]; then echo "XOR|$g$r|PARALLEL|$p"; elif [ $a = 1 ]; then echo "AND|$g$r|POSSIBLE|$p"; fi >> "$new"
  echo "CHNK|pair|$p|(g,r)=$g$r|XOR=$x|XNOR=$((1 - x))|AND=$a|NAND=$((1 - a))|githistory=$((x | a))"
done < <(grep -v -e '^#' -e '^$' .gitignore)
grep -E '^(XOR|AND)\|' .githistory > "$old"
h() { "$1" < "$2" | cut -d' ' -f1; }
end=0
for k in sha256sum md5sum; do
  a=$(h $k "$old"); b=$(h $k "$new"); [ "$a" = "$b" ] && x=0 s="==" || { x=1; s="!="; end=1; }
  echo "CHNK|assert|pair|${k%sum}|$a$s$b|exit=$x"
done
echo "CHNK|pair|exit=$end"
exit $end
