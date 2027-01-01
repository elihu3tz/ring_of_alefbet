#!/bin/bash
# chain.sh NAME STORE OUT [CASE]: the owner's order, 2026-12-30T15:39:05Z, on the files that NAME/record names, read from the git STORE by their sha1:
# "חבר אותו בgitnote בהוצאת sha1 ואז sha3 על שניהם ואם עובר הוצא gitblob וmd5, ואם לא אז sha2 ואז gitblob וmd5, לאחר מכן sha256
#  ואם לא עובר sha2 וחיבור לgitblob נוסף ואז sha256 / אם עובר עטוף בzlib בלי דחיסה"
# CASE: ok | sha3 (its record is wrong) | note (the working copy changed) | gone (changed, and the store does not have it).
# The one more gitblob is the gitnote as the store holds it, by its sha1. OUT/chain.zlib: level 0, root and env at its head as in order/order.sh. exit 0 ==, 125 !=
set -uo pipefail; H=$(cd "$(dirname "$0")" && pwd)/$1 S=$2 O=$3 k=${4:-ok}; rm -rf "$O"; mkdir -p "$O/w"; cd "$O/w" || exit 2
mapfile -t R < <(grep -v '^sha256 ' "$H/record"); want=$(sed -n 's/^sha256 //p' "$H/record"); n=${#R[@]}
s1(){ git hash-object --no-filters "$1"; }; s3(){ openssl dgst -sha3-256 -r "$1" | cut -c1-64; }; s2(){ sha256sum < "$1" | cut -c1-64; }; m5(){ md5sum < "$1" | cut -c1-32; }
say(){ [ "$3" = "$4" ] && e='==' || { e='!='; bad=1; }; echo "CHNK|join|$k|$1|$2|${3:0:8}$e${4:0:8}"; }
all(){ for i in $(seq 0 $((n - 1))); do cat "$i"; done; }
for i in "${!R[@]}"; do read -r p a _ <<< "${R[i]}"; if [ "$i" = 0 ]; then cp "$H/gitnote" 0; else git -C "$S" cat-file blob "$a" > "$i" || exit 2; fi; done
case $k in sha3) read -r p a b c d <<< "${R[0]}"; R[0]="$p $a ${b:1}x $c $d";; note|gone) sed -i '1s/join/j0in/' 0;; esac
bad=0; for i in "${!R[@]}"; do read -r p a _ <<< "${R[i]}"; say sha1 "$p" "$a" "$(s1 "$i")"; done
bad=0; for i in "${!R[@]}"; do read -r p _ b _ <<< "${R[i]}"; say sha3 "$p" "$b" "$(s3 "$i")"; done
if [ $bad = 1 ]; then for i in "${!R[@]}"; do read -r p _ _ c _ <<< "${R[i]}"; say sha2 "$p" "$c" "$(s2 "$i")"; done; fi | tee sha2.1
for i in "${!R[@]}"; do echo "blob $(s1 "$i") $(s3 "$i") $(m5 "$i")"; done > gitblob; cat sha2.1 >> gitblob
for i in "${!R[@]}"; do read -r p _ _ _ d <<< "${R[i]}"; say md5 "$p" "$d" "$(m5 "$i")"; done
echo "CHNK|join|$k|gitblob|$(s1 gitblob)|md5=$(m5 gitblob)"
got=$(all | sha256sum | cut -c1-64); say sha256 all "$want" "$got"; blobs=gitblob
if [ "$got" != "$want" ]; then
  echo "CHNK|join|$k|sha2|$got|one more gitblob"; read -r p a b _ <<< "${R[0]}"
  git -C "$S" cat-file blob "$a" > gitblob2 2> /dev/null && [ "$(s3 gitblob2)" = "$b" ] || { echo "CHNK|join|$k|gitblob 2|$a|not in the store|exit=125"; exit 125; }
  echo "CHNK|join|$k|gitblob 2|$(s1 gitblob2)|md5=$(m5 gitblob2)"; cp gitblob2 0; got=$(all | sha256sum | cut -c1-64); say sha256 all "$want" "$got"; blobs="gitblob gitblob2"
fi
[ "$got" = "$want" ] || { echo "CHNK|join|$k|exit=125"; exit 125; }
python3 -I - "$O/chain.zlib" $(seq 0 $((n - 1))) $blobs <<'P' || exit 125
import sys, zlib
f = lambda b: b"blob %d\0" % len(b) + b   # each part as git frames it
raw = b"root=$elihu3tz\nenv=$els\n\n" + b"".join(f(open(p, "rb").read()) for p in sys.argv[2:])
z = zlib.compress(raw, 0); open(sys.argv[1], "wb").write(z)
print("CHNK|join|zlib|level=0|raw=%d|zlib=%d" % (len(raw), len(z))); sys.exit(0 if zlib.decompress(open(sys.argv[1], "rb").read()) == raw and len(z) > len(raw) else 125)
P
echo "CHNK|join|$k|chain.zlib|sha2=$(s2 "$O/chain.zlib")|exit=0"
