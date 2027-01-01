#!/bin/bash
# run.sh <dir>: nand_close.py on all three clauses, its output read against nand.chnk, its two shell lines left out (the copy run of 2026-12-30T23:28Z), and the three
# counter cases (any two clauses) that answer 125. Owner, 2026-12-30T23:42:44Z: "לדחוף ולהריץ". exit 0 every line ==, 125 one is !=.
set -uo pipefail; export LC_ALL=C.UTF-8; d=$1; rc=0; T=$(mktemp -d); s() { sha256sum < "$1" | cut -c1-64; }
q() { [ "$2" = "$3" ] && e='==' || { e='!='; rc=125; }; echo "CHNK|nand-2sat|$1|$2 $e $3"; }
python3 -I "$d/nand_close.py" > "$T/all"; e=$?; cat "$T/all"
q "clauses 1,2,3|exit" "$e" 0; grep -v '^CHNK|shell|' "$d/nand.chnk" > "$T/copy"; q "clauses 1,2,3|output, nand.chnk without its shell lines" "$(s "$T/all")" "$(s "$T/copy")"
for k in "1 2" "1 3" "2 3"; do python3 -I "$d/nand_close.py" $k > "$T/o"; e=$?; grep '|check|' "$T/o"; q "clauses ${k// /,}|exit" "$e" 125; done
echo "CHNK|nand-2sat|root=$ROOT|env=\$els|exit=$rc"; exit $rc
