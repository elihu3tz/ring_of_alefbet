#!/bin/bash
# run.sh <git dir> <commit of this script> <commit of the files> <venv>: the four z3 files run by z3, each read from its git blob.
# Owner, 2026-12-30T20:04:28Z: "על שורש $elihu3tz ו$els בלבד את ההרצות האלה"; blob ids and sizes: the table in the same message.
# His lines of 2026-12-30T20:01:23Z stand in OWNER; each is put beside what this run gives, == or !=.
# exit: 0 the checks and the stored log ==, 125 one of them !=, 2 a file or a line that cannot be read.
set -uo pipefail
G=$1 R=$2 B=$3 V=$4; T=$(mktemp -d); rc=0
b() { git --git-dir="$G" cat-file blob "$1:$2"; }
two() { echo "md5=$(md5sum < "$1" | cut -c1-32)|sha256=$(sha256sum < "$1" | cut -c1-64)"; }
eq() { if [ "$2" = "$3" ]; then echo "CHNK|z3|$1|$2|=="; else echo "CHNK|z3|$1|$2|!=|$3"; return 125; fi; }
b "$R" z3-run/check.py > "$T/check.py"
echo "CHNK|z3|root=$ROOT|env=$ENV|files=$B|$("$V/bin/python" -I -c 'import z3; print("z3=" + z3.get_version_string())')|python=$("$V/bin/python" -I -c 'import sys; print(sys.version.split()[0])')"

while read -r f id size; do
  b "$B" "$f" > "$T/$(basename "$f")" || exit 2
  eq "blob|$f" "$(git --git-dir="$G" rev-parse "$B:$f")|size=$(wc -c < "$T/$(basename "$f")")" "$id|size=$size" || rc=125
  echo "CHNK|z3|source|$f|$(two "$T/$(basename "$f")")"
done <<'FILES'
gram/src_z3.py 27295ecb8f449a4148ce11848447c0178daa1a01 2155
gram/meta/gates/SCH-GITIGNORE-GATES.smt2 cb0dfd50fbc4dee99fbefdd0c46c58ed0ce43c91 4380
gram/meta/ring/SCH-RING-RATIOS.smt2 523e07c6bab0fd9b8e73d7362cce18a5db3b5f24 2477
gram/root/SCH-VERTICAL.smt 78f7093c0704173362b29e49b6ee6f17a83f64fc 10950
gram/logs/gates-z3.tsv 096c1e5d49cd129c42b86028e5111894840c0db1 1010
FILES

# the three SMT files, by the z3 program of the same package
for x in "SCH-GITIGNORE-GATES.smt2 18" "SCH-RING-RATIOS.smt2 15" "SCH-VERTICAL.smt 14"; do
  set -- $x; e=0; "$V/bin/z3" -in < "$T/$1" > "$T/$1.out" 2> "$T/$1.err" || e=$?
  echo "CHNK|z3|$1|z3 exit=$e|output|$(two "$T/$1.out")"; cat "$T/$1.err"; grep -F '(error' "$T/$1.out"
  c=0; "$V/bin/python" -I "$T/check.py" "$1" "$T/$1.out" "$T/$1.tsv" > "$T/$1.chnk" || c=$?; cat "$T/$1.chnk"
  [ $c = 0 ] && [ $e = 0 ] || rc=125
  eq "$1|OWNER" "$(tail -n 1 "$T/$1.chnk")" "CHNK|z3|$1|checks=$2|match=$2|mismatch=0" || rc=125
done
sed -n '/^14 TABLE/,$p' "$T/SCH-VERTICAL.smt.out" | tail -n +3
eq 'gates-z3.tsv|this run,stored log|sha256' "$(sha256sum < "$T/SCH-GITIGNORE-GATES.smt2.tsv" | cut -c1-64)" "$(sha256sum < "$T/gates-z3.tsv" | cut -c1-64)" || rc=125

# src_z3.py, as it stands
e=0; s=$(date +%s%N); "$V/bin/python" -I "$T/src_z3.py" > "$T/src.out" || e=$?; t=$(( ($(date +%s%N) - s) / 1000000 ))
[ $e = 0 ] && [ "$(head -n 1 "$T/src.out")" = sat ] || rc=125
echo "CHNK|z3|src_z3.py|$(head -n 1 "$T/src.out")|$(($(wc -l < "$T/src.out") - 1)) frames|exit=$e|${t}ms|output|$(two "$T/src.out")"
cat "$T/src.out"
# OWNER hash of src_z3.py beside the source and beside the output; the stored output is in gram/GRAM_report.log. Said, not part of the exit.
O='md5=d89c1844ed66c5d2556598ade772cc4b|sha256=11980daff8b70996f39bd1920a79b392ead1564bea8198934b3c7c3fed321ed2'
eq 'src_z3.py|source,OWNER' "$(two "$T/src_z3.py")" "$O"
eq 'src_z3.py|output,OWNER' "$(two "$T/src.out")" "$O"
b "$B" gram/GRAM_report.log | sed -n '/command output: --verify-z3 source/,/^$/p' | sed '1d;/^$/d' > "$T/stored.out"
eq 'src_z3.py|output,GRAM_report.log' "$(two "$T/src.out")" "$(two "$T/stored.out")"
eq 'src_z3.py|names in order,GRAM_report.log' "$(cut -d' ' -f1 "$T/src.out" | sha256sum | cut -c1-64)" "$(cut -d' ' -f1 "$T/stored.out" | sha256sum | cut -c1-64)"

# one expected value turned: the check sees it
sed '0,/expected sat/s//expected unsat/' "$T/SCH-VERTICAL.smt.out" > "$T/turned"; c=0; "$V/bin/python" -I "$T/check.py" turned "$T/turned" > /dev/null || c=$?
eq 'one expected value turned|exit' "$c" 125 || rc=125
echo "CHNK|z3|exit=$rc"; rm -rf "$T"; exit $rc
