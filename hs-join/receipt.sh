#!/bin/bash
# receipt.sh DIR GITIGNORE FET RUN_JSON: every field of DIR/receipt, met again. exit 0 all ==, 125 one is !=
# Owner, 2026-12-30T16:36:06Z: "קשור לmos fet github recipt"; the order of a receipt, 2026-12-29: "sha1 למי שפתח בקשה, sha3 קבלה עם sha1", "md5 החזרת קבלה חתומה"
# The names source_commit, run_id, attempt are those of the receipt in roa-mos-fet-fuses.yml. RUN_JSON: that attempt of that run, as GitHub gives it.
# The gate is his gate/pair-switch.mos.fet, run as it stands: g = a rule of .gitignore matches DIR/gitkeep, r = it is present; an output at 1.8V reads closed, 0V open.
set -uo pipefail; d=$1; rc=0; f(){ grep "^CHNK|receipt|$1|" "$d/receipt" | tr '|' '\n' | sed -n "s/^$2=//p"; }
eq(){ [ -n "$3" ] && [ "$(f "$1" "$2")" = "$3" ] && e='==' || { e='!='; rc=125; }; echo "CHNK|receipt|$1|$2|$(f "$1" "$2")$e$3"; }
IFS='|' read -r c i a p q < <(python3 -I -c 'import json,sys; j=json.load(open(sys.argv[1])); print("|".join(str(j[k]) for k in ("head_sha","id","run_attempt","path","conclusion")))' "$4")
eq github source_commit "$c"; eq github run_id "$i"; eq github attempt "$a"; eq github path "$p"; eq github conclusion "$q"
n=$d/gitnote; eq place sha1 "$(git hash-object --no-filters "$n")"; eq place sha3 "$(openssl dgst -sha3-256 -r "$n" | cut -c1-64)"; eq place md5 "$(md5sum < "$n" | cut -c1-32)"; eq place gitkeep "$(git hash-object --no-filters "$d/gitkeep")"
eq mos.fet blob "$(git hash-object --no-filters "$3")"
w=$(mktemp -d); git init -q "$w"; cp "$2" "$w/.gitignore"; g=0; git -C "$w" check-ignore -q hs-join/place/gitkeep && g=1; r=0; [ -f "$d/gitkeep" ] && r=1; eq mos.fet g $g; eq mos.fet r $r
read -r x y < <(ngspice -b "$3" 2> /dev/null | awk -v g=$g -v r=$r 'function s(v){return v>1.7?"closed":v<0.1?"open":"none"} $1=="STATE" && ($2>0.9)==g && ($3>0.9)==r {print s($4), s($5)}')
eq mos.fet gitignore "${x:-}"; eq mos.fet githistory "${y:-}"
echo "CHNK|receipt|exit=$rc"; exit $rc
