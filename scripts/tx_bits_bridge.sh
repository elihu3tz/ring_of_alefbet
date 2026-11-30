#!/usr/bin/env bash
set -euo pipefail

# Run from the candidate checkout, with read access to both repositories.
root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
scratch="$(mktemp -d)"
trap 'rm -rf "$scratch"' EXIT

echo '=== 1. Recent Saturn workflow runs ==='
gh run list --repo elihu3tz/ring_of_alefbet --branch state --limit 3 \
  --json name,status,conclusion,createdAt

git init -q --bare "$scratch/st"
git init -q --bare "$scratch/ma"

echo '=== 2. Saturn content anchor ==='
git -C "$scratch/st" fetch -q --depth=1 \
  https://github.com/elihu3tz/ring_of_alefbet.git refs/heads/state
SATURN="$(git -C "$scratch/st" rev-parse FETCH_HEAD)"
echo "SATURN=$SATURN"
ST_BLOB="$(git -C "$scratch/st" show "$SATURN:tx_bits.ts" | git hash-object --stdin)"
echo "SATURN_BLOB=$ST_BLOB"

echo '=== 3. Mars content anchor ==='
git -C "$scratch/ma" fetch -q --depth=1 \
  https://github.com/elihu3tz/ring-of-ma.git refs/heads/alefbet/gimel-txbits-001
MARS="$(git -C "$scratch/ma" rev-parse FETCH_HEAD)"
echo "MARS=$MARS"
MA_BLOB="$(git -C "$scratch/ma" show "$MARS:DELTA/MA-ALEFBET-TXBITS-001/tx_bits.ts" | git hash-object --stdin)"
echo "MARS_BLOB=$MA_BLOB"
CANDIDATE_BLOB="$(git hash-object "$root/tx_bits.ts")"
echo "CANDIDATE_BLOB=$CANDIDATE_BLOB"

echo '=== 4. Mars structure ==='
git -C "$scratch/ma" ls-tree -r --name-only "$MARS" -- DELTA/MA-ALEFBET-TXBITS-001
echo '=== 5. Saturn source header ==='
git -C "$scratch/st" show "$SATURN:tx_bits.ts" | sed -n '1,15p'
echo '=== 6. Saturn existing workflow header ==='
git -C "$scratch/st" show "$SATURN:.github/workflows/tx_bits.yml" | sed -n '1,30p'

echo '=== 7. Candidate and Mars equality ==='
if [[ "$ST_BLOB" == "$MA_BLOB" ]]; then
  echo 'STATE_MATCH=T'
else
  echo 'STATE_MATCH=F (state differs from Mars; candidate checked separately)'
fi
if [[ "$CANDIDATE_BLOB" != "$MA_BLOB" ]]; then
  echo 'CANDIDATE_MATCH=F' >&2
  exit 1
fi
echo 'CANDIDATE_MATCH=T'
git -C "$scratch/ma" show "$MARS:DELTA/MA-ALEFBET-TXBITS-001/tx_bits.ts" > "$scratch/mars.ts"
cmp "$root/tx_bits.ts" "$scratch/mars.ts"

echo '=== 8. Torn-line and codec regression ==='
node --experimental-strip-types --no-warnings "$root/tx_bits.ts" | tee "$scratch/selftest.out"
grep -Eq '^1 clean[[:space:]]*:[[:space:]]*T([[:space:]]|$)' "$scratch/selftest.out"
grep -Eq '^2 torn line[[:space:]]*:[[:space:]]*U bytes U at \[ 5 \]$' "$scratch/selftest.out"
grep -Eq '^3 bit flip[[:space:]]*:[[:space:]]*F([[:space:]]|$)' "$scratch/selftest.out"
grep -Eq '^4 cut short[[:space:]]*:[[:space:]]*U([[:space:]]|$)' "$scratch/selftest.out"
grep -Eq '^5 NOT2[[:space:]]*:[[:space:]]*T->F F->T U->U R->R$' "$scratch/selftest.out"
echo 'CHNK|tx_bits|bridge|done|T|candidate=Mars; regression=5/5'
