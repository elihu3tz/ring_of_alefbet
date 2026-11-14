#!/bin/sh
# understand.sh -- compress my understanding into the envelope, then read it back.
#  compress: every file of the understanding becomes a git blob (git stores each one as zlib),
#            one tree, one commit on refs/understanding with the previous one as parent: derive + add.
#  read back: several git commands run at the same time on that commit; each sees it another way.
E=/c/Users/elihu/Downloads/x86-mini-emulator/logic/.envelope
M=/c/Users/elihu/.claude/projects/C--Users-elihu-Downloads/memory
L=/c/Users/elihu/Downloads/x86-mini-emulator/logic
S=/c/Users/elihu/Downloads/x86-mini-emulator/logic/observe   # was the session scratchpad; the same inode lives in both
G="git --git-dir=$E -c user.name=elihu -c user.email=elihu100@gmail.com"
entries=""
add() { b=$($G hash-object -w "$1"); entries="$entries$(printf '100644 blob %s\t%s' "$b" "$2")
"; }
for f in "$M"/*.md;  do add "$f" "memory.$(basename "$f")"; done
for f in core.jl rewire.jl formats.jl; do add "$L/$f" "kernel.$f"; done
for f in assertbyte.py modes.py grepmodes.py hashscan.py numwire.py turns.py understand.sh; do add "$S/$f" "tools.$f"; done
add "$S/exits256.cells" "input.exits256.cells"; add "$S/quarter256.cells" "input.quarter256.cells"
t=$(printf '%s' "$entries" | $G mktree)
p=$($G rev-parse -q --verify refs/understanding) && par="-p $p" || par=""
c=$($G commit-tree $t $par -m "understanding at $(date -u +%H:%M:%S)")
$G update-ref refs/understanding $c
echo "commit $c  parent ${p:-none}"
# raw size vs the zlib object git keeps on disk
raw=0; z=0
for b in $($G ls-tree $c | awk '{print $3}'); do
  raw=$((raw + $($G cat-file -s $b)))
  o="$E/objects/$(echo $b | cut -c1-2)/$(echo $b | cut -c3-)"
  [ -f "$o" ] && z=$((z + $(stat -c %s "$o")))
done
echo "raw $raw bytes -> zlib $z bytes on disk"
