#!/bin/bash
# arc.sh <map>: connects the two bases by the arcs of the map. The namespace base arrives in $NS (from the jobs that ran SCH);
# the arc "back" lands on the isolated inode when md5 and sha2 of every file equal what the walk started from. Read from the end.
set -u
here=$(cd "$(dirname "$0")" && pwd -P); iso="$here/../els-sch/isolated"
files=(H4.u8 NOT-STATE.u8 SCH-K3.circuit.u8 SCH-RUN.u8 k3.txt)
awk -f "$here/walk.awk" "$1"; w=$?; echo "CHNK|walk|exit=$w"
start=$(bash "$here/base.sh" "$iso" "${files[@]}"); land=$(printf '%s\n' "${NS-}" | sed '/^$/d')
rc=$w
echo "--- assert, end to start"
while read -r f m s; do
  read -r _ m2 s2 < <(awk -v f="$f" '$1 == f' <<< "$land"; echo) || true
  for p in "md5 $m ${m2:-}" "sha2 $s ${s2:-}"; do
    read -r h a b <<< "$p"; [ "$a" = "${b:-}" ]; e=$?; [ $e = 0 ] || rc=1
    echo "CHNK|assert|back|$f|$h|$a==${b:-}|exit=$e"
  done
done < <(tac <<< "$start")
for h in md5 sha256; do echo "CHNK|circle|${h/sha256/sha2}|$(${h}sum <<< "$start" | cut -d' ' -f1)==$(${h}sum <<< "$land" | cut -d' ' -f1)"; done
echo "CHNK|circle|exit=$rc"; exit $rc
