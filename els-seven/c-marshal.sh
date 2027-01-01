#!/bin/bash
# run.sh <c-marshal dir> <.els log> <ymlc log>: the shared content and the two logs go into C marshal, run, are compiled with shc, run again from the .ghc,
# and sha256 of what comes out is read against what went in. compare.ghc = tar of the .cghc and the .shc, as chunkic.ghc is a tar. exit 0, or 125.
set -uo pipefail; export LC_ALL=C.UTF-8
d=$1; o=$(mktemp -d); mkdir "$o/x"; rc=0; s() { sha256sum < "$1" | cut -c1-64; }
q() { [ "$2" = "$3" ] && e='==' || { e='!='; rc=125; }; echo "CHNK|marshal|$1|$2 $e $3"; }
E='^CHNK\|(shell\|ymlc\.pack|step)\|'; I='^CHNK\|[a-z.]+\|environment=\.els\|run=[^|]+\|exit='
cp "$2" "$o/els.in"; cp "$3" "$o/ymlc.in"; grep -vE "$I" "$2" > "$o/shared.in"; grep -vE "$E" "$3" | grep -vE "$I" > "$o/shared.2"; q "shared|.els log, ymlc log" "$(s "$o/shared.in")" "$(s "$o/shared.2")"
for n in shared els ymlc; do
  python3 -I "$d/frame.py" "$o/$n.in" "$o/$n.cghc"; tcsh -f "$o/$n.cghc" > "$o/$n.c"; echo "CHNK|marshal|$n.cghc|tcsh|exit=$?|lines=$(wc -l < "$o/$n.c")"; q "$n|in, C marshal" "$(s "$o/$n.in")" "$(s "$o/$n.c")"
  shc -r -f "$o/$n.cghc" -o "$o/$n.shc" > /dev/null 2>&1; echo "CHNK|marshal|$n.shc|shc|exit=$?"
done
tar --format=ustar --owner=root:0 --group=root:0 --numeric-owner --mtime=@0 --sort=name -C "$o" -cf "$d/compare.ghc" shared.cghc els.cghc ymlc.cghc shared.shc els.shc ymlc.shc
tar -C "$o/x" -xf "$d/compare.ghc"
for n in shared els ymlc; do "$o/x/$n.shc" > "$o/$n.g"; echo "CHNK|marshal|compare.ghc|$n.shc|exit=$?"; q "$n|in, out of the .ghc" "$(s "$o/$n.in")" "$(s "$o/$n.g")"; done
echo "CHNK|ghc|compare.ghc|bytes=$(wc -c < "$d/compare.ghc")|members=$(tar tf "$d/compare.ghc" | wc -l)|md5=$(md5sum < "$d/compare.ghc" | cut -c1-32)|sha1=$(sha1sum < "$d/compare.ghc" | cut -c1-40)|sha256=$(s "$d/compare.ghc")"
echo "CHNK|marshal|ident=8|root=$ROOT|env=$ENV|exit=$rc"; exit $rc
