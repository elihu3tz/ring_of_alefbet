#!/bin/bash
# run.sh <git dir> <commit>: yml, by hand to ymlc, run on C++; at the same time and in the other direction py, by hand to pyc, run on #F.
# Owner, 2026-12-30T18:36:07Z:
#   "הרץץ yml, שנה לymlc לפי הרצה והרץ (שינוי ידני)" / "במקביל בהרצה הפוכה הרץ py אז שנה לpyc לפני הרצה והרץ"
#   "הרץ בהרצות הפוכות והשהה את הזיפ" / "בYML YMLC צריך לשנות לשורש $elihu3tz ו$els בסביבה ולא לבצע על שכפול אלא bash על ymlc"
# Every file is read from its git blob through a pipe. The status law, 2026-12-29: "הexit של צד אחד זה $status ושל השני זה 255-$status".
# The boundary: "yml וymlc (שכבת הגבול) ממלאים אותו תפקיד כמו py וpyc". Only the two programs and the lines of each side stand in T.
set -uo pipefail
G=$1 R=$2; T=$(mktemp -d); rc=0
b() { git --git-dir="$G" cat-file blob "$R:$1"; }
s() { sha256sum | cut -c1-64; }
eq() { if [ "$2" = "$3" ]; then echo "CHNK|$1|${2:0:16}|=="; else echo "CHNK|$1|${2:0:16}!=${3:0:16}|exit=125"; rc=125; fi; }
b yml-ymlc/f.cpp | g++ -std=c++17 -O2 -Wall -Wextra -ffp-contract=off -x c++ - -o "$T/f" || exit 2
b yml-ymlc/f.py > "$T/f.py"
cpp() { "$T/f" "$1" <(b els-model/C.marshal) <(b els-model/E.marshal); }
py() { python3 -I -B "$T/f.py" "$1" <(b els-model/C.marshal) <(b els-model/E.marshal); }

# by hand: the envelope lines written here, F in base 85 from C++
ymlc() { printf '%s\n\n' '.WRITING: YMLC' 'ARCH: UINT8' 'ROOT: "$elihu3tz"' 'ENV: "$els"' "SOURCE: {file: F.yml, sha256: \"$(b yml-ymlc/F.yml | s)\"}" 'BASE: 85'; echo 'F: |'; b yml-ymlc/F.yml | "$T/f" b85; printf '\n.END: YMLC\n'; }
# by hand: the 16 bytes of the header written here, magic, flags 3 (checked hash), the hash of F.py; the code object from Python
pyc() { python3 -I -c 'import importlib.util as i,sys;b=sys.stdin.buffer.read();sys.stdout.buffer.write(i.MAGIC_NUMBER+bytes([3,0,0,0])+i.source_hash(b))' < <(b els-model/F.py); b els-model/F.py | python3 -I -B "$T/f.py" code; }

one() { local o e; o=$("$2" "$3"); e=$?; echo "CHNK|round=$4|$1|$o|exit=$e"; return $e; }
A() { b yml-ymlc/F.yml | one 'C++|yml|base=64' cpp "$1" "$2" || return; ymlc | one 'C++|ymlc|base=85|by hand' cpp "$1" "$2"; }
B() { b els-model/F.py | one 'Python|#F|py' py "$1" "$2" || return; pyc | one 'Python|#F|pyc|by hand' py "$1" "$2"; }
python3 -c 'import sys; print("CHNK|python|%s|tag=%s" % (sys.version.split()[0], sys.implementation.cache_tag))'
i=0; for w in "fwd rev" "rev fwd"; do
  set -- $w; i=$((i + 1)); A "$1" $i > "$T/A" & p=$!; B "$2" $i > "$T/B" & q=$!   # both sides at once
  wait $p; x=$?; wait $q; y=$?; cat "$T/A" "$T/B"; [ $x$y = 00 ] || rc=125
  echo "CHNK|round=$i|yml,ymlc=$1|py,pyc=$2|\$status=$x|255-\$status=$((255 - y))|sum=$((x + 255 - y))"
done
F=$(b yml-ymlc/F.yml | "$T/f" bytes | s)
eq 'F|sha256|ymlc,yml' "$(ymlc | "$T/f" bytes | s)" "$F"; eq 'F|sha256|py,yml' "$(b els-model/F.py | python3 -I -B "$T/f.py" bytes | s)" "$F"; eq 'F|sha256|pyc,yml' "$(pyc | python3 -I -B "$T/f.py" bytes | s)" "$F"
eq 'F.ymlc|by hand,blob' "$(ymlc | s)" "$(b yml-ymlc/F.ymlc | s)"
if [ "$(python3 -c 'import sys; print(sys.implementation.cache_tag)')" = cpython-313 ]; then eq 'F.pyc|by hand,els-model/F.pyc' "$(pyc | s)" "$(b els-model/F.pyc | s)"; fi
eq 'root,env|yml,ymlc' "$( { b yml-ymlc/F.yml; b yml-ymlc/F.ymlc; } | grep -cxF -e 'ROOT: "$elihu3tz"' -e 'ENV: "$els"')" 4
# one digit or one byte of F changed: 125 on each of the four (in the pyc the high part at C=720/1440)
n=0; for c in "ymlc|cpp" "b yml-ymlc/F.yml|cpp"; do ${c%|*} | sed '30s/^\(  .\{20\}\)./\1Z/;31s/^\(  .\{20\}\)./\1Y/' | "${c#*|}" rev > /dev/null; [ $? = 125 ] && n=$((n + 1)); done
b els-model/F.py | sed '30s,\\xf8\\xbf,\\xf9\\xbf,' | py rev > /dev/null; [ $? = 125 ] && n=$((n + 1))
pyc | python3 -I -c 'import sys;b=bytearray(sys.stdin.buffer.read());k=b.find(b"(\xa0\x05\0\0")+5+39*719+11;b[k]^=1;sys.stdout.buffer.write(b)' | py rev > /dev/null; [ $? = 125 ] && n=$((n + 1))
eq 'F changed|125' "$n" 4
echo 'CHNK|zlib|hold|NOT(executed)'
echo "CHNK|yml,ymlc,py,pyc|exit=$rc"; rm -rf "$T"; exit $rc
