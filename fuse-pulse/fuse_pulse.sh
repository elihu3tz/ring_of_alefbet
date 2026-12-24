#!/usr/bin/env bash
# fuse_pulse.sh — one pulse through the 56 fuses, and its echo.
# A pulse is a commit, as in plan/pulse.cells and ring.yml: first parent = the station's head,
# second parent = the previous pulse, tree unchanged, NOT in K3 at every hop (T->F, F->T, U->U).
# Station = first folder of the fuse path. A fuse that is not T is carried: out=U.
#   fuse_pulse.sh <repo dir> <fuses.chnk> <start commit> <start value T|F|U>
# Writes commits only. The last line is "TIP <sha>"; the caller pushes it.
set -euo pipefail
export LC_ALL=C.UTF-8
R=$1; LIST=$2; START=$(git -C "$R" rev-parse "$3^{commit}"); v=$4
case "$v" in T|F|U) ;; *) echo "bad start value"; exit 2;; esac
tree=$(git -C "$R" rev-parse "$START^{tree}")
declare -A HEAD SEEN
prev=$START; from=start; i=0; nT=0; nF=0; nU=0; stations=0
echo "CHNK|fuse|pulse|start|0|v=$v|${START:0:7}"
while IFS='|' read -r c agent kind key path tri want; do
  [ "$c" = CHNK ] || continue
  s=${path%%/*}
  if [ -z "${SEEN[$want]:-}" ]; then      # identity of the bytes: recompute the git blob sha1
    if got=$(git -C "$R" cat-file blob "$want" 2>/dev/null | git hash-object --stdin) && [ "$got" = "$want" ]; then SEEN[$want]=T
    elif git -C "$R" cat-file -e "$want" 2>/dev/null; then SEEN[$want]=F; else SEEN[$want]=U; fi
  fi
  fuse=${SEEN[$want]}; case $fuse in T) nT=$((nT+1));; F) nF=$((nF+1));; U) nU=$((nU+1));; esac
  vin=$v
  if [ "$fuse" = T ]; then case $vin in T) v=F;; F) v=T;; *) v=U;; esac; else v=U; fi
  if [ -z "${HEAD[$s]:-}" ]; then HEAD[$s]=$START; stations=$((stations+1)); fi
  p=(-p "${HEAD[$s]}"); [ "$prev" = "${HEAD[$s]}" ] || p+=(-p "$prev")
  out=$(GIT_AUTHOR_NAME="$s" git -C "$R" commit-tree "$tree" "${p[@]}" -m "pulse: $from → $s, fuse $i ${path#*/}, fuse=$fuse in=$vin out=$v")
  echo "CHNK|$s|$from|fuse|$i|${path#*/}|fuse=$fuse|in=$vin|out=$v|${out:0:7}"
  HEAD[$s]=$out; prev=$out; from=$s; i=$((i+1))
done < "$LIST"
echo "CHNK|fuse|pulse|sum|stations=$stations|fuses=$i|T=$nT|F=$nF|U=$nU"
echo "echo=fuses|close=${from}|out=$v|pulse=${prev:0:7}|by=${START:0:7}|utc=$(date -u +%FT%TZ)"
echo "TIP $prev"
[ "$i" = 56 ] || exit 125
