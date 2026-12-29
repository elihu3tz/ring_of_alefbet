#!/usr/bin/env bash
# return.sh OUT STEP_EXIT: what runtime.R returned and the step's exit, as two fields, no translation.
# Statuses defined in handshake/chnk-handshake.mlc (chunkic): 0 every law holds, 125 a law breaks,
# 2 a bad record (nothing decided), 3 NAK; any other status is not decided. 124 stays a timeout.
# Hub's reading (handshake-helper, Dec 29 01:06Z): CHNK|runtime.R|returned=<value>|exit=<step exit>.
# Results are read from the end to the start (owner: "בקריאת התוצאות מהסוף להתחלה כassert").
out=$1; step=${2:-U}
if [ ! -s "$out" ]; then echo "CHNK|runtime.R|returned=2|exit=$step|decided=bad record"; exit 2; fi
r=$(tac "$out" | sed -n 's/^EXIT=\([0-9]*\)$/\1/p' | head -1)
[ -n "$r" ] || { echo "CHNK|runtime.R|returned=2|exit=$step|decided=bad record"; exit 2; }
case "$r" in 0) dec="every law holds";; 125) dec="a law breaks";; 2) dec="bad record";; 3) dec="NAK";; *) dec="not decided";; esac
[ "$step" = 124 ] && dec="timeout"
echo "CHNK|runtime.R|returned=$r|exit=$step|decided=$dec"
[ "$step" = 124 ] && exit 124
exit "$r"
