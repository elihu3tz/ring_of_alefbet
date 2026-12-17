#!/usr/bin/env bash
# chunkic send — passes one CHNK line to a letter, alone: no agent, no session.
#   bash send.sh <letter> 'CHNK|from|to|kind|ID|T/F/U|text'
# 1. Go checks the line (7 fields, K3 state).  2. one fire= line is appended to
# state:fire.cells, the ring's shared channel (wake.yml pulses it when Actions run).
# 3. plain push, append only; on a race it rebases and retries. No force, nothing deleted.
set -euo pipefail
export LC_ALL=C.UTF-8
here=$(cd -- "$(dirname -- "$0")" && pwd)
to=${1:?letter}; line=${2:?CHNK line}
case "$line" in *$'\n'*) echo "one line only" >&2; exit 2;; esac
printf '%s\n' "$line" | go run "$here/go/verify.go" >/dev/null || { echo "CHNK|chunkic|$to|send|-|F|line rejected by verify" ; exit 1; }
v=$(printf '%s' "$line" | cut -d'|' -f6)
repo=${CHUNKIC_REPO:-https://github.com/elihu3tz/ring_of_alefbet}
work=$(mktemp -d); trap 'rm -rf "$work"' EXIT
git clone -q --depth 1 --branch state "$repo" "$work/st"
cd "$work/st"
for try in 1 2 3 4; do
  printf 'fire=%s|from=chunkic|v=%s|⟵ %s|by=chunkic (no agent)|utc=%s\n' "$to" "$v" "$line" "$(date -u +%FT%TZ)" >> fire.cells
  git add fire.cells
  git -c user.name=elihu3tz -c user.email=elihu3tz@gmail.com commit -qm "chunkic: one line to $to"
  if git push -q origin HEAD:state 2>/dev/null; then
    echo "CHNK|chunkic|$to|send|$(git rev-parse --short HEAD)|T|delivered to state:fire.cells"; exit 0
  fi
  git fetch -q --depth 1 origin state && git reset -q --hard origin/state; sleep $try
done
echo "CHNK|chunkic|$to|send|-|F|push refused 4 times"; exit 1
