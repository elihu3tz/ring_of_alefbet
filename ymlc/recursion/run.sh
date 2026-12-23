#!/usr/bin/env bash
# Runs v1.tcsh and v2.tcsh unchanged: forward cases, the same cases in reversed order,
# 255-x of each exit (pardes jl/yashir_permission.py reverse), and KNOT of the state
# (ymlc/spec.ymlc K3.KNOT). Writes CHNK lines to $1/{forward,reverse,knot}.chnk.
OUT=${1:?out dir}; mkdir -p "$OUT"
D=$(cd "$(dirname "$0")" && pwd); V1=$D/v1.tcsh; V2=$D/v2.tcsh
run(){ local f=$1 el=$2; shift 2; local out rc
  if [ "$el" = "-" ]; then out=$(env -u limit tcsh -f "$f" "$@" 2>&1); rc=$?
  else out=$(env limit="$el" tcsh -f "$f" "$@" 2>&1); rc=$?; fi
  printf 'CHNK|%s|args=[%s]|env_limit=%s|exit=%s|reverse=%s|lines=%s|last=%s\n' "$(basename "$f" .tcsh)" "$*" "$el" "$rc" "$((255-rc))" \
    "$(printf '%s\n' "$out" | grep -c 'CHNK|RECURSION')" "$(printf '%s\n' "$out" | tail -1)"; }
C1=( '-|' '-|T' '-|F' '-|U' '-|X' '-|T 0' '-|F 0' '-|X 0' '-|U 0' '-|U null' )
for L in 8 15 85; do C1+=( "$L|U 0" "$L|U null" "$L|U $L" ); done
C2=( '-|' '-|T' '-|F' '-|U' '-|X' '-|T 0' '-|F 0' '-|X 0' '-|U 0' '-|U null' )
for L in 8 15 85; do C2+=( "-|U 0 $L" "-|U null $L" "-|U $L $L" "-|U $((L+1)) $L" "-|U abc $L" "-|U -1 $L" "-|U 0 U" ); done
C2+=( '8|U 0' )
sha256sum "$V1" "$V2" | sed 's/^/CHNK|sha256|/' | tee "$OUT/scripts.chnk"
{ for c in "${C1[@]}"; do run "$V1" "${c%%|*}" ${c#*|}; done
  for c in "${C2[@]}"; do run "$V2" "${c%%|*}" ${c#*|}; done; } | tee "$OUT/forward.chnk"
{ for ((i=${#C1[@]}-1;i>=0;i--)); do c=${C1[i]}; run "$V1" "${c%%|*}" ${c#*|}; done
  for ((i=${#C2[@]}-1;i>=0;i--)); do c=${C2[i]}; run "$V2" "${c%%|*}" ${c#*|}; done; } | tee "$OUT/reverse.chnk"
{ for s in "T F" "F T" "U U"; do set -- $s; for t in "0" "0 8" "0 15" "0 85"; do
    printf 'CHNK|KNOT|%s->%s|' "$1" "$2"; run "$V2" - "$2" $t; done; done; } | tee "$OUT/knot.chnk"
f=$(cut -d'|' -f2-5 "$OUT/forward.chnk" | sort); r=$(cut -d'|' -f2-5 "$OUT/reverse.chnk" | sort)
[ "$f" = "$r" ] && echo "CHNK|reverse_vs_forward|exits|same" || echo "CHNK|reverse_vs_forward|exits|differ"
