#!/bin/bash
# chain.sh <dir> <text> <out>: the text goes from one runtime to the next, each in its own base, and comes back. exit 0 every sha256 is ==, 125 one is !=
# Owner, 2026-12-30T16:44:14Z: "כל אחת בבסיס אחר", "Ubuntu base64", "$els base 85", "marshal ymlc base15/16 תלוי עם או בלי מעטפת"; 16:44:26Z: "כעת אתה יכול לחבר"
# Node.js 64 -> Node.jl 85 -> R 15 (e=1) and 16 (e=0) -> Node.js text. Which runtime has which base is read from the order of his words.
set -uo pipefail; d=$1 t=$2 o=$3; mkdir -p "$o"; rc=0; s(){ sha256sum < "$1" | cut -c1-64; }; w=$(s "$t")
echo "CHNK|chain|text|bytes=$(wc -c < "$t")|sha256=$w"
node "$d/base.js" 64 "$t" "$o/64"; r=$?; echo "CHNK|chain|Node.js|base=64|digits=$(wc -c < "$o/64")|exit=$r"
julia --startup-file=no "$d/Base.jl" "$o/64" "$o/85"; r=$?; echo "CHNK|chain|Node.jl|base=85|digits=$(wc -c < "$o/85")|exit=$r"
for e in 1 0; do
  Rscript --vanilla "$d/base.R" "$o/85" $e "$o/e$e" || rc=125
  node "$d/base.js" text "$o/e$e" "$o/back$e" || rc=125; g=$(s "$o/back$e" 2> /dev/null); [ "$g" = "$w" ] && q='==' || { q='!='; rc=125; }
  echo "CHNK|chain|e=$e|back to the text|sha256=$g|$q"
done
python3 -I - "$t" "$o/64" "$o/85" "$o/e0" <<'P' || rc=125
import base64, marshal, sys
t, a, b, c = (open(p, "rb").read() for p in sys.argv[1:]); r = [base64.b64decode(a) == t, base64.b85decode(b) == t, marshal.loads(bytes.fromhex(c.decode())) == t]
print("CHNK|chain|CPython reads 64, 85, marshal in 16|%s" % ("==" if all(r) else "!= %s" % r)); sys.exit(0 if all(r) else 125)
P
echo "CHNK|chain|exit=$rc"; exit $rc
