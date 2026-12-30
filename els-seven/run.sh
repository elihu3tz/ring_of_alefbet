#!/bin/bash
# run.sh <els-seven dir> [<lean>]: the seven files the owner sent, run on $els under $elihu3tz. Each file is read as it is, and what it says is held against a new run.
# Owner, 2026-12-30T23:29:02Z: "הרץ גם את אלה אבל על $els $elihu3tz"
# exit 0 every line ==, 125 one is !=.
set -uo pipefail; d=$1 L=${2:-}; rc=0; T=$(mktemp -d); s() { sha256sum < "$1" | cut -c1-64; }
q() { [ "$2" = "$3" ] && e='==' || { e='!='; rc=125; }; echo "CHNK|seven|$1|$2 $e $3"; }
for f in "$d"/*.txt "$d"/sha256.sh; do echo "CHNK|seven|file|$(basename "$f")|bytes=$(wc -c < "$f")|sha256=$(s "$f")"; done
q "run-52536415746-2.txt, its copy run-52536415746-2 2.txt" "$(s "$d/run-52536415746-2.txt")" "$(s "$d/run-52536415746-2 2.txt")"
# sha256.sh on the two logs, held against sha256.txt, line by line
bash "$d/sha256.sh" "$d/run-52536415746-2.txt" "$d/rerun-4cdc0ddb.txt" > "$T/sha256"; e=$?; echo "CHNK|seven|sha256.sh|exit=$e"
q "sha256.sh now, sha256.txt" "$(s "$T/sha256")" "$(s "$d/sha256.txt")"; diff "$T/sha256" "$d/sha256.txt" | sed 's/^/CHNK|seven|diff|/'
# c-marshal.txt: C marshal again on the same two logs; the .ghc is new bytes at every shc build, so its own line is left out of the comparison
cp "$d/frame.py" "$T/"; bash "$d/c-marshal.sh" "$T" "$d/run-52536415746-2.txt" "$d/rerun-4cdc0ddb.txt" > "$T/c" 2>/dev/null; e=$?; echo "CHNK|seven|c-marshal.sh|exit=$e"
grep '^CHNK|ghc|' "$T/c" | sed 's/^/CHNK|seven|new|/'
q "c-marshal now, c-marshal.txt, the .ghc line left out" "$(grep -v '^CHNK|ghc|\|^CHNK|shell|' "$T/c" | sha256sum | cut -c1-64)" "$(grep -v '^CHNK|ghc|\|^CHNK|shell|' "$d/c-marshal.txt" | sha256sum | cut -c1-64)"
# Certificate.txt: the text of lean-cnf/Certificate.lean, run in Lean 4 on files/chnk_branch.cnf
q "Certificate.txt, lean-cnf/Certificate.lean" "$(git hash-object --no-filters "$d/Certificate.txt")" "${CERT_BLOB:-none}"
if [ -n "$L" ]; then
  cp "$d/Certificate.txt" "$T/Certificate.lean"; cp "$d/chnk_branch.cnf" "$T/"; q "chnk_branch.cnf" "$(s "$T/chnk_branch.cnf")" 58d059e5162afe4756321e8d9a3555e7bebd129b66ffb1252bb0c8098fa1522e
  e=0; (cd "$T" && "$L" Certificate.lean) > "$T/cert.log" 2>&1 || e=$?; sed 's/^/CHNK|seven|lean|/' "$T/cert.log"
  q "Certificate.lean|$("$L" --version | head -1)|exit" "$e" 0; q "Certificate.lean|sorry" "$(grep -ci sorry "$T/cert.log" || true)" 0
fi
echo "CHNK|seven|root=$ROOT|env=\$els|exit=$rc"; exit $rc
