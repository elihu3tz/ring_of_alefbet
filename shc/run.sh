#!/usr/bin/env bash
# run.sh <git dir> <commit>: every .shc of the namespace, run as its own .sh source documents it, and each compared with that source.
# Owner, 2026-12-30T23:56:13Z: "הרץ shc". The .shc are his, compiled by his own workflows (shc -r -f <x>.sh -o <x>.shc); nothing here is rebuilt.
# chunkic.shc runs in debian:stable-slim, as chunkic.yml has it ("not in an Ubuntu userland"); arcs.shc as idles-fuses.yml runs it, with its platform cpu.
# Also the crypto100 of his lines (shc/pairs.chnk), by shc/crypto100.sh. Read only: no push, nothing written back to any branch.
set -uo pipefail
G=$1 R=$2; W=$PWD; rc=0
b() { git --git-dir="$G" cat-file blob "$R:$1"; }
get() { mkdir -p "$(dirname "$1")"; b "$1" > "$1"; }
say() { echo "CHNK|shc|$1|exit=$2"; [ "$2" = 0 ] || rc=125; }
cmp_sh() { if [ "$1" = "$2" ]; then echo "CHNK|shc|$3|shc==sh"; else echo "CHNK|shc|$3|shc!=sh"; rc=125; fi; }
eq() { if [ "$1" = "$2" ]; then echo "CHNK|$3|=="; else echo "CHNK|$3|!="; rc=125; fi; }
list() { git --git-dir="$G" ls-tree -r --name-only "$R" -- "$1"; }

for f in chunkic.shc chunkic.sh hs/hs.shc hs/hs.sh hs/gitnote hs/gitkeep envelope-z3/ids.shc envelope-z3/ids.sh \
         idles-fuses/arcs.sh idles-fuses/ymlc.sh shc/crypto100.sh shc/pairs.chnk; do get "$f"; done
for f in $(list idles-fuses/pyc) $(list plumbing); do get "$f"; done
chmod 755 chunkic.shc hs/hs.shc envelope-z3/ids.shc plumbing/hour.shc idles-fuses/pyc/arcs.shc
echo "CHNK|shc|files|$(list . | grep -c '\.shc$') in the namespace|$(file -b chunkic.shc | cut -d, -f1,2)"

# chunkic.shc 0..15, in debian:stable-slim, beside its own source in the same image
o=$(docker run --rm -v "$W:/c" -w /c debian:stable-slim sh -c 'for i in $(seq 0 15); do ./chunkic.shc $i || exit 2; done' 2>&1); e=$?
p=$(docker run --rm -v "$W:/c" -w /c debian:stable-slim sh -c 'for i in $(seq 0 15); do sh chunkic.sh $i || exit 2; done' 2>&1)
say "chunkic.shc|0..15|debian:stable-slim" $e; cmp_sh "$o" "$p" chunkic.shc
echo "CHNK|shc|chunkic.shc|BOOL=$(printf '%s\n' "$o" | sed -n 's/^BOOL=//p' | tr -d '\n')"

# hs.shc GITNOTE GITKEEP
o=$(./hs/hs.shc hs/gitnote hs/gitkeep); e=$?; p=$(bash hs/hs.sh hs/gitnote hs/gitkeep)
say "hs/hs.shc|gitnote,gitkeep" $e; cmp_sh "$o" "$p" hs/hs.shc; printf '%s\n' "$o" | sed 's/^CHNK|hs|/CHNK|shc|hs|/'

# ids.shc <git dir>: the ids of the namespace, the runs and jobs through the API
o=$(./envelope-z3/ids.shc "$G" 2>&1); e=$?; p=$(bash envelope-z3/ids.sh "$G" 2>&1)
say "envelope-z3/ids.shc|the ids of the namespace" $e; cmp_sh "$o" "$p" envelope-z3/ids.shc
echo "CHNK|shc|envelope-z3/ids.shc|==|$(printf '%s\n' "$o" | grep -c '|==$')/$(printf '%s\n' "$o" | grep -c '^CHNK|ids|')"

# arcs.shc cpu: the fuses and the REST arc, the compiled files only, in a ymlc shell of its own
o=$(cd "$W" && ./idles-fuses/pyc/arcs.shc cpu 2>&1); e=$?; say "idles-fuses/pyc/arcs.shc|cpu" $e
printf '%s\n' "$o" | grep '^CHNK' | grep -vE '^CHNK\|shell' | sed 's/^CHNK|/CHNK|shc|arcs|/' | head -6

# hour.shc: one hour of plumbing, from this root; what the state of .els does not give it, the exit says
o=$(cd plumbing && PLUMB="$W/plumbing" STATE="$W/.state" ./hour.shc 2>&1); e=$?; say "plumbing/hour.shc|one hour" $e
printf '%s\n' "$o" | grep '^CHNK' | sed 's/^CHNK|/CHNK|shc|hour|/' | head -4

# crypto100 of his lines
c=$(bash shc/crypto100.sh shc/pairs.chnk); e=$?
echo "CHNK|crypto100|shc/pairs.chnk|lines=$(grep -c . shc/pairs.chnk)|sha256 x100=$c|exit=$e"
echo "CHNK|crypto100|PAIR=$(grep -c '^CHNK|PAIR|' shc/pairs.chnk)|B4=$(grep -c '|B4|' shc/pairs.chnk)|BC=$(grep -c '|BC|' shc/pairs.chnk)|RT=T|$(grep -c 'RT=T' shc/pairs.chnk)"
# his two sets of lines, the one with the local gates (shc/pairs.chnk) and the one with the remote acknowledgement (shc/pairs-remote.chnk)
get shc/pairs-remote.chnk
for m in B4 BC; do
  a=$(sed -n "s/^CHNK|PAIR|[A-F0-9]*,B7|$m|FWD=\\(.*\\)|REV=\\(.*\\)|RT=T$/\\1 \\2/p" shc/pairs.chnk | sort -u)
  c=$(sed -n "s/^CHNK|LOCAL|$m|FWD=\\(.*\\)|REV=\\(.*\\)$/\\1 \\2/p" shc/pairs-remote.chnk)
  eq "$a" "$c" "pairs|$m|FWD,REV|his two sets"
done
echo "CHNK|pairs|rows|$(grep -c '^CHNK|PAIR|' shc/pairs.chnk)|$(grep -c '^CHNK|PAIR|' shc/pairs-remote.chnk)|round trip|$(grep -c 'RT=T' shc/pairs.chnk)/16|$(sed -n 's/^CHNK|LOCAL_ROUND_TRIP|//p' shc/pairs-remote.chnk)"
echo "CHNK|pairs|REMOTE_ACK|$(sed -n 's/^CHNK|REMOTE_ACK|//p' shc/pairs-remote.chnk)|tunnel=$(sed -n 's/^CHNK|NODE_ADAPTER_TUNNEL|//p' shc/pairs-remote.chnk)|remote run=$(sed -n 's/^CHNK|REQUESTED_REMOTE_RUN|//p' shc/pairs-remote.chnk)"
echo "CHNK|crypto100|shc/pairs-remote.chnk|lines=$(grep -c . shc/pairs-remote.chnk)|sha256 x100=$(bash shc/crypto100.sh shc/pairs-remote.chnk)"
echo "CHNK|shc|exit=$rc"; exit $rc
