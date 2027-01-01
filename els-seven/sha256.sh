#!/bin/bash
# sha256.sh <log of .els> <log of the copy>: envelope lines (shell, step) and the six run-id lines apart, the rest side by side. exit 0, or 125.
A=$1; B=$2; rc=0; S() { sha256sum | cut -c1-64; }
E='^CHNK\|(shell\|ymlc\.pack|step)\|'; I='^CHNK\|[a-z.]+\|environment=\.els\|run=[^|]+\|exit='
P() { if [ "$2" = "$3" ]; then o='=='; else o='!='; rc=125; fi; echo "CHNK|sha256|$1|$2 $o $3"; }
echo "CHNK|sha256|.els log|lines=$(wc -l < "$A")|$(S < "$A")"; echo "CHNK|sha256|ymlc log|lines=$(wc -l < "$B")|$(S < "$B")"
P "envelope lines|.els 0" "$(grep -cE "$E" "$A")" 0; P "envelope lines|ymlc 6x3" "$(grep -cE "$E" "$B")" 18
P "run-id lines" "$(grep -cE "$I" "$A")" "$(grep -vE "$E" "$B" | grep -cE "$I")"
P "run-id lines, run= left out" "$(grep -E "$I" "$A" | sed -E 's/run=[^|]+/run=/' | S)" "$(grep -vE "$E" "$B" | grep -E "$I" | sed -E 's/run=[^|]+/run=/' | S)"
P "shared lines" "$(grep -vcE "$I" "$A")" "$(grep -vE "$E" "$B" | grep -vcE "$I")"
P "shared content" "$(grep -vE "$I" "$A" | S)" "$(grep -vE "$E" "$B" | grep -vE "$I" | S)"
echo "CHNK|sha256|exit=$rc"; exit $rc
