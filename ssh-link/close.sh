#!/bin/bash
# close.sh <links> [<close>]: the circle over the lines of <links>, closed and, with <close>, held against the close that stands in the repo.
# Owner's order, 2026-12-23: "אמת בmd5 במקום sha256 כל קישור ואז לבר ביניהם ואמת בsha2 חיבור כל זוג אם יוצא מעגל אז על כולו בצע sha1 ואז עם הmount השלם sha256"
# It reads the lines alone: no link is opened, no key is read. exit 0 closed, 125 the close is !=
set -euo pipefail
mapfile -t L < "$1"; n=${#L[@]}; M=() P=
for x in "${L[@]}"; do m=$(printf %s "$x" | md5sum | cut -c1-32); M+=("$m"); echo "CHNK|circle|md5|$m|$(cut -d'|' -f3,4 <<< "$x")"; done
for ((i = 0; i < n; i++)); do p=$(printf %s "${M[i]}${M[(i + 1) % n]}" | sha256sum | cut -c1-64); P+=$p; echo "CHNK|circle|pair|$((i + 1))-$(((i + 1) % n + 1))|sha2=${p:0:8}"; done
c=$(printf %s "$P" | sha1sum | cut -c1-40); z=$({ printf %s "$c"; cat "$1"; } | sha256sum | cut -c1-64)
[ $# = 1 ] && { echo "$z"; exit 0; }
[ "$z" = "$(cat "$2")" ] || { echo "CHNK|circle|close|sha1=$c|sha256=$z|!=|exit=125"; exit 125; }
echo "CHNK|circle|close|links=$n|sha1=$c|sha256=$z|==|exit=0"
