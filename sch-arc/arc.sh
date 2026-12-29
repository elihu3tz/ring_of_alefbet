#!/bin/bash
# arc.sh <map>: connects the two bases by the arcs of the map. The namespace base arrives in $NS (from the jobs that ran SCH);
# the arc "back" lands on the isolated inode when md5 and sha2 of every file equal what the walk started from. Read from the end.
# returned: 0 ==, 125 !=, 2 nothing arrived at that base (handshake/chnk-handshake.mlc).
set -u
here=$(cd "$(dirname "$0")" && pwd -P); iso="$here/../els-sch/isolated"
files=(H4.u8 NOT-STATE.u8 SCH-K3.circuit.u8 SCH-RUN.u8 k3.txt)
awk -f "$here/walk.awk" "$1"; w=$?; echo "CHNK|walk|returned=$w|other=$((255 - w))"
start=$(bash "$here/base.sh" "$iso" "${files[@]}"); land=$(printf '%s\n' "${NS-}" | sed '/^$/d')
rc=$w
echo "--- assert, end to start"
while read -r f m s; do
  m2= s2=; read -r _ m2 s2 < <(awk -v f="$f" '$1 == f' <<< "$land") || true
  for p in "md5 $m ${m2:-}" "sha2 $s ${s2:-}"; do
    read -r h a b <<< "$p"; if [ -z "${b:-}" ]; then e=2; elif [ "$a" = "$b" ]; then e=0; else e=125; fi
    [ $e = 0 ] || [ $rc = 125 ] || rc=$e
    echo "CHNK|assert|back|$f|$h|$a==${b:-}|returned=$e|other=$((255 - e))"
  done
done < <(tac <<< "$start")
for h in md5 sha256; do echo "CHNK|circle|${h/sha256/sha2}|$(${h}sum <<< "$start" | cut -d' ' -f1)==$(${h}sum <<< "$land" | cut -d' ' -f1)"; done
echo "CHNK|circle|returned=$rc|other=$((255 - rc))|exit=$rc"; exit $rc
