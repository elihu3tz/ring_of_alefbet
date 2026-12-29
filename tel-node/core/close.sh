#!/usr/bin/env bash
# close.sh core|nocore|gate <dir>: the 44 cases as pairs of bits, closed by a gate with the C core and by a gate without it.
# Owner, 2026-12-29T01:19:39Z: "CNOT על ליבת הC וNOT בלי הליבה, כנל NAND וAND/Xor"; 01:20:06Z: "Julia הנח שכבר עובד מהצד שאתה לא רואה של הליבה אחרי הגבול".
# core runs in the ymlc.pack shell, nocore outside it, gate closes both through post_gate. js.bits: stdout has text | exit is not 0, from the JavaScript.
# Two fields in a line: returned = what the check returned, exit = the exit of this step.
set -u
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P); d=$2; mkdir -p "$d"
say() { echo "CHNK|$1|returned=$2|exit=$3"; exit "$3"; }
count() { awk '{x[$1]++; n[$3]++} END{printf "XOR 1=%d 0=%d|NAND 1=%d 0=%d", x[1], x[0], n[1], n[0]}' "$1"; }
case "$1" in
core)
  cc -std=c11 -O2 -Wall -o "$d/gate" "$here/gate.c" || say "core|cc" $? 2
  "$d/gate" < "$here/js.bits" > "$d/core.out"; rc=$?
  echo "CHNK|core|c=1|CNOT,NAND|cases=$(wc -l < "$here/js.bits")|$(count "$d/core.out")"; say core $rc $rc ;;
nocore)
  sh "$here/nocore.sh" < "$here/js.bits" > "$d/nocore.out"; rc=$?
  echo "CHNK|nocore|c=0|XOR,AND,NOT|cases=$(wc -l < "$here/js.bits")|$(count "$d/nocore.out")"; say nocore $rc $rc ;;
gate)
  g="${SRC:-}/gate/post_gate.py"; [ -f "$g" ] || g="$here/../post_gate.pyc"
  echo "CHNK|julia|main.jl|behind the border|assumed by the owner"
  python3 -I "$g" CHNK main.x "$d/core.out" "$d/nocore.out"; rc=$?
  [ -z "${GITHUB_OUTPUT:-}" ] || echo "returned=$rc" >> "$GITHUB_OUTPUT"
  echo "CHNK|post.gate|source=$(basename "$g")|core,nocore"; say "post.gate|cases" $rc $rc ;;
*) say close 2 2 ;;
esac
