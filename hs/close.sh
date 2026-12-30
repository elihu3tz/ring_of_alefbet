#!/bin/bash
# close.sh HS OUT: one round. Owner, 2026-12-30T15:17:38Z:
# "בצע סגירת hs בgitnote והוצא gitblob כshc וחשב md5 והפוך לzlib במידה ומשלים חישוב sha256 תקין ואם לא אז sha2 המחכה להתחברות gitblob נוסף"
# sha256 == : OUT/hs.zlib, level 0, root and env in its head as in order/order.sh. sha256 != : OUT/hs.sha2, state=WAIT. exit 0 ==, 125 !=
set -uo pipefail; H=$1 O=$2; mkdir -p "$O"; f(){ sed -n "s/^$1=//p" "$H/gitblob"; }
rc=0; "$H/hs.shc" "$H/gitnote" "$H/gitkeep" || rc=$?
md=$(md5sum < "$H/hs.shc" | cut -c1-32); [ "$md" = "$(f gitblob_md5)" ] && e='==' || { e='!='; rc=125; }
echo "CHNK|hs|gitblob|md5|$md$e$(f gitblob_md5)"
s=$(cat "$H/gitnote" "$H/gitkeep" "$H/hs.shc" | sha256sum | cut -c1-64)
if [ $rc = 0 ] && [ "$s" = "$(f sha256)" ]; then
  python3 -I - "$H/hs.shc" "$O/hs.zlib" <<'P' || exit 125
import sys, zlib
b = open(sys.argv[1], "rb").read(); h = b"root=$elihu3tz\nenv=$els\n\n"
open(sys.argv[2], "wb").write(zlib.compress(h + b, 0))
sys.exit(0 if zlib.decompress(open(sys.argv[2], "rb").read()) == h + b else 125)
P
  echo "CHNK|hs|sha256|$s|==|zlib=$(git hash-object --no-filters "$O/hs.zlib")|exit=0"
else
  echo "CHNK|hs|sha2|$s|state=WAIT|for=one more gitblob" | tee "$O/hs.sha2"; echo "CHNK|hs|sha256|!=|exit=125"; exit 125
fi
