#!/bin/bash
# run-pyc.sh <dir> <python 3.13>: nand_close.pyc, nand_close.py with its 16-byte header by hand (magic f30d0d0a of 3.13, flags 3 = checked hash,
# then the 8-byte hash of nand_close.py), as els-model/els.pyc. Run by its name; its output read against nand.chnk and against the .py, and the
# three counter cases answer 125. Owner, 2026-12-30T23:51:58Z: "לדחוף ולהריץ לאחר שינוי ידני של py לpyc". exit 0 every line ==, 125 one is !=.
set -uo pipefail; export LC_ALL=C.UTF-8; d=$1 P=$2; rc=0; T=$(mktemp -d); s() { sha256sum < "$1" | cut -c1-64; }
q() { [ "$2" = "$3" ] && e='==' || { e='!='; rc=125; }; echo "CHNK|nand-pyc|$1|$2 $e $3"; }
echo "CHNK|nand-pyc|$("$P" --version)|header=$(head -c 16 "$d/nand_close.pyc" | od -An -tx1 | tr -d ' \n')|bytes=$(wc -c < "$d/nand_close.pyc")"
q "header, hash of nand_close.py" "$(head -c 16 "$d/nand_close.pyc" | tail -c 8 | od -An -tx1 | tr -d ' \n')" "$("$P" -I -c 'import importlib.util,sys;print(importlib.util.source_hash(open(sys.argv[1],"rb").read()).hex())' "$d/nand_close.py")"
"$P" -B "$d/nand_close.pyc" > "$T/all"; e=$?; cat "$T/all"; q "nand_close.pyc|exit" "$e" 0
grep -v '^CHNK|shell|' "$d/nand.chnk" > "$T/copy"; q "nand_close.pyc output, nand.chnk without its shell lines" "$(s "$T/all")" "$(s "$T/copy")"
"$P" -I "$d/nand_close.py" > "$T/py"; q "nand_close.pyc output, nand_close.py output" "$(s "$T/all")" "$(s "$T/py")"
for k in "1 2" "1 3" "2 3"; do "$P" -B "$d/nand_close.pyc" $k > "$T/o"; e=$?; grep '|check|' "$T/o"; q "nand_close.pyc clauses ${k// /,}|exit" "$e" 125; done
echo "CHNK|nand-pyc|root=$ROOT|env=\$els|exit=$rc"; exit $rc
