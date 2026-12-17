#!/bin/sh
# unpack an MLC/1 container. Each file is one section:
#   .FILE "<path>" <bytes>
#           <every line of the file, after an 8-space indent (IDENT = 8)>
#   .END
# An empty line inside the file is written as 8 spaces, so nothing is ambiguous.
# Exit 0 when every file's `wc -c` equals its <bytes>, 3 otherwise (written as a .NOT_CHNK frame).
set -eu
m=${1:?FILE.mlc}; out=${2:-.}
mkdir -p "$out"
awk -v OUT="$out" '
  /^\.FILE "[^"]*" [0-9]+$/ {
    p = $2; gsub(/"/, "", p); f = OUT "/" p; want[f] = $3
    d = f; sub(/\/[^\/]*$/, "", d); system("mkdir -p \"" d "\"")
    printf "" > f; inside = 1; next
  }
  inside && /^\.END$/ { close(f); inside = 0; next }
  inside { if (substr($0, 1, 8) != "        ") { print "BAD " NR > "/dev/stderr"; exit 2 }
           printf "%s\n", substr($0, 9) > f }
  END { for (f in want) print want[f], f > (OUT "/.want") }
' "$m"
st=0
while read -r b f; do
  got=$(wc -c < "$f" | tr -d " ")
  if [ "$got" = "$b" ]; then echo "        $b $f"
  else printf '.NOT_CHNK\n        OPERAND = "%s"\n        BYTES_SAID = %s\n        BYTES_GOT = %s\n        RESULT = T\n.END\n' "$f" "$b" "$got"; st=3; fi
done < "$out/.want"
rm -f "$out/.want"
exit $st
