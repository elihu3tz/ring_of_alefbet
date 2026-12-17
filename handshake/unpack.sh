#!/bin/sh
# unpack an xmlc/1 container: every <file path="…" bytes="…"><![CDATA[…]]></file> is written as is.
# sh unpack.sh FILE.xmlc [out-dir]     exit 3 if a file's byte count differs from its bytes="…"
set -eu
x=${1:?FILE.xmlc}; out=${2:-.}
mkdir -p "$out"
awk -v OUT="$out" '
  /^  <file path="[^"]*" section="[^"]*" bytes="[0-9]*"><!\[CDATA\[$/ {
    p = $0; sub(/.*<file path="/, "", p); sub(/".*/, "", p)
    b = $0; sub(/.* bytes="/, "", b); sub(/".*/, "", b)
    f = OUT "/" p; d = f; sub(/\/[^\/]*$/, "", d); system("mkdir -p \"" d "\"")
    printf "" > f; want[f] = b; inside = 1; first = 1; next
  }
  inside && /^\]\]><\/file>$/ { close(f); inside = 0; next }
  inside { printf "%s\n", $0 > f }
  END { for (f in want) print want[f], f > "/dev/stderr" }
' "$x" 2> "$out/.want"
st=0
while read -r b f; do
  got=$(wc -c < "$f" | tr -d " ")
  if [ "$got" = "$b" ]; then echo "  $b $f"; else echo "  NAK $f said=$b got=$got"; st=3; fi
done < "$out/.want"
rm -f "$out/.want"
exit $st
