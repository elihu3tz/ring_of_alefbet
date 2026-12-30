#!/bin/bash
# [OUT=dir] run.sh <dir> <gitnote> [<file>]: Node.js, Node.jl and R at the same time, each on both receipts, each on its own. exit 0 the three normal forms are ==, 125 !=
# Owner, 2026-12-30T16:41:55Z: "הרץ אותן ביחד על Nod.js Node.jl והרצת R runtime". A runtime that is not there gives its own exit (127); none stands in for it.
# Normal form: each commit and run of the file, then of the gitnote, then commits n/n, run ids n/n, and a line for each field of a run that differs.
set -uo pipefail; d=$1 g=$2 f=${3:-$1/github-receipts.json}; o=${OUT:-$(mktemp -d)}; mkdir -p "$o"; rc=0
node "$d/node.js" "$f" "$g" "$o/node.js" > "$o/1" 2>&1 & p1=$!
julia --startup-file=no "$d/Node.jl" "$f" "$g" "$o/Node.jl" > "$o/2" 2>&1 & p2=$!
Rscript --vanilla "$d/runtime.R" "$f" "$g" "$o/R" > "$o/3" 2>&1 & p3=$!
i=0; for p in $p1 $p2 $p3; do i=$((i + 1)); wait $p; e=$?; cat "$o/$i"; echo "CHNK|$(cut -d' ' -f$i <<< 'Node.js Node.jl R')|exit=$e"; [ $e = 0 ] || rc=125; done
for x in Node.jl R; do cmp -s "$o/node.js" "$o/$x" && q='==' || { q='!='; rc=125; }; echo "CHNK|receipts|Node.js$q$x"; done
[ -f "$o/node.js" ] && grep -vE '^(file|gitnote)\|' "$o/node.js" | sed 's/^/CHNK|receipts|/'; echo "CHNK|receipts|exit=$rc"; exit $rc
