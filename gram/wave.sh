#!/bin/bash
# wave.sh — computes o9..o18 and the exit byte for ACTIVATION 0 and 1, asserts the wave closes.
set -u
not(){ echo $((1-$1)); }
and9(){ local r=1; for b in "$@"; do r=$((r&b)); done; echo $r; }
match8(){ # MATCH8(byte, pattern): NAND8 of bit==pattern bit
  local r=1 i; for i in 0 1 2 3 4 5 6 7; do r=$((r & (1 - (((($1>>i)&1) ^ (($2>>i)&1)))))); done; echo $r; }
fail=0
for o08 in "1 1 1 1 1 1 1 1 1" "1 1 1 1 0 1 1 1 1"; do
  o9=$(and9 $o08); o10=$(not $o9); o11=$(not $o10)
  w=$o11; wave=""; for k in 12 13 14 15 16 17 18; do w=$(not $w); wave+="o$k=$w "; done
  o18=$w; byte=$o18   # b0=o18, b1..b7=0
  [[ $o11 == $o9 && $o18 == $(not $o11) ]] || fail=1
  e00=$(match8 $byte 0); e01=$(match8 $byte 1)
  ready=U; if [[ $o11 == 0 ]]; then mv=F; else mv=U; fi
  printf 'CHNK|wave|o0..o8=%s|o9=%s o10=%s o11=%s|%s|EXIT=%d %08d|e00=%s e01=%s|main_valid=%s\n' \
    "${o08// /}" $o9 $o10 $o11 "$wave" $byte "$(echo "obase=2;$byte" | bc)" $e00 $e01 $mv
done
[[ $fail == 0 ]] && echo "CHNK|wave|closed=T" || { echo "CHNK|wave|closed=F"; exit 1; }
