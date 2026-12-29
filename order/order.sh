#!/usr/bin/env bash
# order.sh NOTE [CASE] -- the owner's order, 2026-12-29T02:38Z: 3 degenerate agents, one process each, then sha2 decides the way.
# 1 gitnote+sha1 | 2 gitkeep+sha3 | 3 gitblob+md5 | sha2 == -> gitnote.zlib, gitkeep.zlib, sha256 | sha2 != -> A one more gitblob, B sha256 at once
# CASE: ok | sha2 (its record is wrong) | note (the working copy changed) | gone (changed, and the object is missing too). exit 0 ==, 125 !=
set -uo pipefail
n=$(realpath "$1"); k=${2:-ok}; d=$(mktemp -d); cd "$d"; git init -q --bare s; h(){ "$1" "$2" | cut -d' ' -f1; }; s3(){ openssl dgst -sha3-256 -r "$1" | cut -d' ' -f1; }
z(){ python3 -c 'import zlib,sys;b=open(sys.argv[1],"rb").read();open(sys.argv[1]+".zlib","wb").write(zlib.compress(b"root=$elihu3tz\nenv=$els\n\n"+b,0))' "$1"; }
uz(){ python3 -c 'import zlib,sys;h,b=zlib.decompress(open(sys.argv[1],"rb").read()).split(b"\n\n",1);assert h==b"root=$elihu3tz\nenv=$els";sys.stdout.buffer.write(b)' "$1"; }
# root and env are written only when a zlib is opened (the owner, 02:38Z)
( cp "$n" gitnote; printf 'gitnote_sha1=%s\n' "$(git -C s hash-object -w "$d/gitnote")" > r1 )                                    # agent 1
( { cat r1; echo "gitnote_sha3=$(s3 gitnote)"; } > gitkeep; echo "gitkeep_sha1=$(git -C s hash-object -w "$d/gitkeep")" > r2; echo "gitkeep_sha3=$(s3 gitkeep)" >> r2 )  # agent 2
( { cat r2; echo "gitnote_md5=$(h md5sum gitnote)"; echo "gitkeep_md5=$(h md5sum gitkeep)"; echo "sha2=$(cat gitnote gitkeep | sha256sum | cut -d' ' -f1)"; } > gitblob )     # agent 3
f(){ sed -n "s/^$1=//p" "$2"; }
want=$(cat gitnote gitkeep | sha256sum | cut -d' ' -f1); o=$(f gitnote_sha1 gitkeep)
case $k in sha2) sed -i 's/^sha2=./sha2=x/' gitblob;; note) sed -i '1s/co/c0/' gitnote;; gone) sed -i '1s/co/c0/' gitnote; rm -f "s/objects/${o:0:2}/${o:2}";; esac
md=$([ "$(h md5sum gitnote)" = "$(f gitnote_md5 gitblob)" ] && echo == || echo '!=')
got=$(cat gitnote gitkeep | sha256sum | cut -d' ' -f1)
r(){ [ "$1" = "$want" ] && echo "== exit 0" || echo "!= exit 125"; }
if [ "$got" = "$(f sha2 gitblob)" ]; then
  z gitnote; z gitkeep; c=$( { uz gitnote.zlib; uz gitkeep.zlib; } | sha256sum | cut -d' ' -f1); echo "CHNK|order|$k|md5 $md|sha2 ==|2 zlib|sha256 $(r "$c")|root=\$elihu3tz|env=\$els"; [ "$c" = "$want" ] || exit 125
else
  b=$(r "$got")
  if git -C s cat-file blob "$o" > n2 2>/dev/null && [ "$(s3 n2)" = "$(f gitnote_sha3 gitkeep)" ]; then
    { echo "gitblob_sha1=$(git hash-object gitblob)"; echo "gitnote_sha1=$o"; echo "sha2=$(cat n2 gitkeep | sha256sum | cut -d' ' -f1)"; } > gitblob2
    a=$(r "$(f sha2 gitblob2)"); else a="!= exit 125 (object missing)"; fi
  grep -lE 'root=|env=' r1 r2 gitkeep gitblob gitblob2 2>/dev/null && exit 125
  echo "CHNK|order|$k|md5 $md|sha2 !=|B at once: sha256 $b|A one more gitblob: sha256 $a|no zlib, no root/env"; [[ $a == ==* ]] || exit 125
fi
