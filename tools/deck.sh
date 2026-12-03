#!/usr/bin/env bash
# tools/deck.sh — rebuild the REG-GAME-02 deck (ERR001-005) with git plumbing only, print every sha.
# The expected answers are not here; only the objects each card names.
set -euo pipefail
export GIT_DIR=${1:-$(mktemp -d)/deck.git}; git init -q --bare "$GIT_DIR"
export GIT_AUTHOR_NAME=card GIT_AUTHOR_EMAIL=c@x GIT_COMMITTER_NAME=card GIT_COMMITTER_EMAIL=c@x
export GIT_AUTHOR_DATE=2026-12-03T00:00:00Z GIT_COMMITTER_DATE=2026-12-03T00:00:00Z
h(){ printf "$1" | git hash-object -w --stdin; }
mk(){ t=$(printf '100644 blob %s\tout\n' "$1" | git mktree); git commit-tree "$t" ${2:+-p "$2"} -m "$3"; }
echo "ERR001 first.yaml=$(h 'inner_radius: 1\n') first.yml=$(h 'inner_radius: null\n')"
r=$(h 'outer: 3\n'); t2=$(printf '100644 blob %s\treal.yml\n' "$r" | git mktree)
echo "ERR002 real.yml=$r tree=$t2 commit=$(git commit-tree "$t2" -m 'gate 2: outer=3 decided by 2 sources')"
echo "ERR003 gate2=$(h 'outer: 3\n') gate3=$(h 'outer: 3\r\n')"
echo "ERR004 before=$(h 'a: open\nb: open\n') next=$(h 'a: open\n')"
k1=$(mk "$(h 'handoff 1\n')" "" g4); k2=$(mk "$(h 'handoff 2\n')" "$k1" g5); k3=$(mk "$(h 'handoff 3\n')" "$k1" g5b)
git update-ref refs/heads/run "$k2"
echo "ERR005 k1=$k1 k2=$k2 k3=$k3"
echo "ERR005 cas: $(git update-ref refs/heads/run "$k3" "$k1" 2>&1 || true)"
