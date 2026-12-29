#!/usr/bin/env bash
# connect.sh: tel-node on the connection that is already there, plumbing/ of @elihu3tz: tsc -> Node.jl (host.jl) -> pyaml -> gate/channel.x, in .els.
# Owner, 2026-12-29T00:40:03Z: "יש כבר חיבור Node.jl על שער channel.x על המעטפת בגיטהאב (ymlc) אם תחבר לשם".
# His files run as they are. Only in the runner, a copy of plumbing.yml gets one more step, tel-node, right after the gate (channel.444).
# Env: SRC (checkout of @elihu3tz), TEL (this folder), NODEJL, and what plumbing/hour.sh asks for.
set -u
gate='  - {id: channel.444,'
step='  - {id: tel-node, run: '\''mkdir -p "$ELS/tel"; env OUT="$ELS/tel" bash "$TEL/run.sh" > "$OUT/tel-node.chnk" 2>&1; rc=$?; cat "$OUT/tel-node.chnk"; exit $rc'\''}'
export TEL="${TEL:-$(cd "$(dirname "$0")" && pwd -P)}" PLUMB="$(mktemp -d)/plumbing"
cp -r "$SRC/plumbing" "$PLUMB" || exit 2
[ "$(grep -cF -- "$gate" "$SRC/plumbing/plumbing.yml")" = 1 ] || { echo "CHNK|connect|channel.444|not one step in plumbing.yml|exit=125"; exit 125; }
G="$gate" S="$step" awk '{print} index($0, ENVIRON["G"]) == 1 {print ENVIRON["S"]}' "$SRC/plumbing/plumbing.yml" > "$PLUMB/plumbing.yml"
b() { git hash-object --no-filters "$1"; }
for f in plumbing/host.jl plumbing/run.ts plumbing/hour.py plumbing/activate.sh plumbing/plumbing.yml gate/channel.x; do echo "CHNK|connect|$f|blob=$(b "$SRC/$f")"; done
# the copy without the new step must be his file, by md5 and sha2
end=0
for k in sha256sum md5sum; do
  x=$("$k" < "$SRC/plumbing/plumbing.yml" | cut -d' ' -f1); y=$(S="$step" awk '$0 != ENVIRON["S"]' "$PLUMB/plumbing.yml" | "$k" | cut -d' ' -f1)
  [ "$x" = "$y" ] && { s="=="; e=0; } || { s="!="; e=125; end=125; }
  echo "CHNK|assert|plumbing.yml|${k%sum}|$x$s$y|exit=$e"
done
[ $end = 0 ] || exit $end
echo "CHNK|connect|tel-node|after=channel.444|exit=0"
bash "$PLUMB/hour.sh"; rc=$?
echo "CHNK|connect|exit=$rc"
exit $rc
