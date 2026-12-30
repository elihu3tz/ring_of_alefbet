#!/bin/bash
# lean.sh <els-seven dir> <lean>: els-seven/Certificate.txt run in Lean 4 by its full path, as lean-cnf.yml does, so that include_str finds chnk_branch.cnf beside it.
# Run 52862746344 called it by a bare name: "cannot compute parent directory of `Certificate.lean`", exit=1. els-seven/run.sh is left as it is.
# Owner, 2026-12-30T23:29:02Z: "הרץ גם את אלה אבל על $els $elihu3tz". exit 0 every line ==, 125 one is !=.
set -uo pipefail; d=$1 L=$2; rc=0; T=$(mktemp -d); s() { sha256sum < "$1" | cut -c1-64; }
q() { [ "$2" = "$3" ] && e='==' || { e='!='; rc=125; }; echo "CHNK|seven-lean|$1|$2 $e $3"; }
cp "$d/Certificate.txt" "$T/Certificate.lean"; cp "$d/chnk_branch.cnf" "$T/"
q "Certificate.txt" "$(s "$d/Certificate.txt")" a51c5d15a41ad7238befee2f7298086a518cdc1ed545ebcc30247607033a67c8
q "chnk_branch.cnf" "$(s "$T/chnk_branch.cnf")" 58d059e5162afe4756321e8d9a3555e7bebd129b66ffb1252bb0c8098fa1522e
e=0; "$L" "$T/Certificate.lean" > "$T/cert.log" 2>&1 || e=$?; sed 's/^/CHNK|seven-lean|lean|/' "$T/cert.log"
q "Certificate.lean|$("$L" --version | head -1)|exit" "$e" 0; q "Certificate.lean|sorry" "$(grep -ci sorry "$T/cert.log" || true)" 0
q "sat, axioms" "$(grep -c "'sat' depends on axioms: \[propext, Quot.sound\]" "$T/cert.log")" 1
q "unique, axioms" "$(grep -c "'unique' depends on axioms: \[propext, Quot.sound\]" "$T/cert.log")" 1
echo "CHNK|seven-lean|root=$ROOT|env=\$els|exit=$rc"; exit $rc
