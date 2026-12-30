#!/bin/bash
# keep.sh DIR ORDER [write]: the gitkeep on DIR/gitnote, in the form of hs/gitkeep (gitnote_sha1, gitnote_sha3), then the owner's order/order.sh on the same gitnote.
# Owner, 2026-12-30T16:23:40Z: "בצע gitkeep על gitnote לפי פורמט והמשך". exit 0 ==, 125 !=
# Where DIR holds a record and a gitblob (chain.sh), the gitblob is met again from the hashes of the record: the file that the record names is not needed, and not here.
set -uo pipefail; d=$1 k=$(basename "$1"); n=$d/gitnote
keep(){ printf 'gitnote_sha1=%s\ngitnote_sha3=%s\n' "$(git hash-object --no-filters "$n")" "$(openssl dgst -sha3-256 -r "$n" | cut -c1-64)"; }
blob(){ printf 'gitblob_sha1=%s\ngitblob_md5=%s\nsha256=%s\n' "$(git hash-object --no-filters "$n")" "$(md5sum < "$n" | cut -c1-32)" "$(sha256sum < "$n" | cut -c1-64)"; }
wrap(){ python3 -I -c 'import sys,zlib; sys.stdout.buffer.write(zlib.compress(b"root=$elihu3tz\nenv=$els\n\n" + open(sys.argv[1], "rb").read(), 0))' "$n"; }   # no compression, as order.sh
[ "${3:-}" = write ] && { keep > "$d/gitkeep"; [ -f "$d/record" ] || { blob > "$d/gitblob"; wrap > "$d/gitnote.zlib"; }; exit 0; }
[ "$(keep)" = "$(cat "$d/gitkeep")" ] || { echo "CHNK|gitkeep|$k|!=|exit=125"; exit 125; }
echo "CHNK|gitkeep|$k|$(tr '\n' '|' < "$d/gitkeep")=="; h(){ echo "CHNK|gitkeep|$k|$1|sha1=$(git hash-object --no-filters "$d/$1")|sha3=$(openssl dgst -sha3-256 -r "$d/$1" | cut -c1-64)|md5=$(md5sum < "$d/$1" | cut -c1-32)"; }; h gitnote; h gitkeep
for c in ok sha2; do bash "$2" "$n" $c || exit 125; done
if [ -f "$d/record" ]; then
  grep -v '^sha256 ' "$d/record" | awk '{print "blob", $2, $3, $5}' | cmp - "$d/gitblob" && [ "$(sed -n 's/^gitnote //p' "$d/record")" = "$(sed -n 's/^gitnote_sha1=//p' "$d/gitkeep") $(sed -n 's/^gitnote_sha3=//p' "$d/gitkeep") $(sha256sum < "$n" | cut -c1-64) $(md5sum < "$n" | cut -c1-32)" ] || { echo "CHNK|gitkeep|$k|record|!=|exit=125"; exit 125; }
  h gitblob; echo "CHNK|gitkeep|$k|record|gitblob|==|the file itself: hashes only"
fi
if [ -f "$d/gitnote.zlib" ]; then   # owner, 2026-12-30T16:24:23Z: "בצע md5 על הgitblob והמשך"
  [ "$(blob)" = "$(cat "$d/gitblob")" ] && wrap | cmp - "$d/gitnote.zlib" || { echo "CHNK|gitkeep|$k|gitblob|!=|exit=125"; exit 125; }
  echo "CHNK|gitblob|$k|$(tr '\n' '|' < "$d/gitblob")=="; echo "CHNK|zlib|$k|gitnote.zlib|level=0|sha2=$(sha256sum < "$d/gitnote.zlib" | cut -c1-64)|=="
fi
echo "CHNK|gitkeep|$k|exit=0"
