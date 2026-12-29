#!/usr/bin/env bash
# return.sh OUT STEP_EXIT: one returned value for both handshakes, from runtime.R's output (draft).
# Shared values (hub side, gate/post_gate.py): 0 = open (==), 125 = closed (!=), 2 = missing or empty input; 124 stays timeout.
# Reading (agent's, not the owner's words): runtime.R EXIT=0 (ACTIVATION=1) -> 0; EXIT=1 (NOT_ROOT=1) -> 125; no EXIT line -> 2.
# Results are read from the end to the start (owner: "בקריאת התוצאות מהסוף להתחלה כassert").
out=$1; step=${2:-U}
[ -s "$out" ] || { echo "CHNK|return|runtime.R|value=2|step_exit=$step|reason=missing"; exit 2; }
ex=$(tac "$out" | sed -n 's/^EXIT=\([0-9]*\)$/\1/p' | head -1)
case "$ex" in
  0) v=0 ;; 1) v=125 ;; "") v=2 ;; *) v=125 ;;
esac
[ "$step" = 124 ] && v=124
for k in ROOT NOT_ROOT ACTIVATION AUTO_EXIT; do
  echo "CHNK|return|runtime.R|$k=$(tac "$out" | sed -n "s/^$k=//p" | head -1)"
done
echo "CHNK|return|runtime.R|EXIT=${ex:-none}|value=$v|step_exit=$step"
exit $v
