#!/bin/bash
# feedback.sh <dir> <decoder>: the log of every Lean run goes to base 16 in bash and comes back, and md5 and sha2 of the two are read against each other.
# Owner, 2026-12-30T21:47:21Z: "בצע feadback בבסיס 16 bash על ymlc בשורש $elihu3tz להרצות הlean"; 21:51:29Z, on the environment: "כן על $els (תתקן מנקודה לדולר)"
# <dir> holds run.json, jobs.json and <job id>.log as GitHub gives them. The base 16 is the one of receipts-3/base.R without the envelope:
# marshal s, the length, the text; <decoder> is receipts-3/base.js, which reads the same digits a second time in Node.js.
# The lines are those of feedback() in plumbing/hour.py: input==output, asserted from the end to the start.
# The exit of a Lean run is the runner's own line in its log, 0 when there is none, as in exit-read/exit_read.py. It is said and never changes the exit here.
# exit: 0 every md5 and sha2 is ==, 125 one is !=, 2 a run has no log yet: not decided
set -uo pipefail; export LC_ALL=C ENV='$els'
d=$1 js=$2; T=$(mktemp -d); rc=0 n=0 eq=0 seen=0 none=0; A=()
hex() { od -An -v -tx1 "$1" | tr -d ' \n' | tr a-f A-F; }
le() { printf '%08X' "$1" | sed -E 's/(..)(..)(..)(..)/\4\3\2\1/'; }                    # 4 bytes, the low one first
enc() { printf 73; le "$(wc -c < "$1")"; hex "$1"; }                                     # text -> base 16
dec() { [ "$(head -c 10 "$1")" = "73$(le $((($(wc -c < "$1") - 10) / 2)))" ] || return 125; printf "$(tail -c +11 "$1" | sed 's/../\\x&/g')"; }   # base 16 -> text
m() { md5sum < "$1" | cut -c1-32; }; s() { sha256sum < "$1" | cut -c1-64; }; q() { [ "$1" = "$2" ] && printf '%s==%s' "$1" "$2" || printf '%s!=%s' "$1" "$2"; }

run=$(jq -r .id "$d/run.json").$(jq -r .run_attempt "$d/run.json")
echo "CHNK|feedback|$(jq -r .name "$d/run.json")|run=$run|sha=$(jq -r '.head_sha[0:7]' "$d/run.json")|base=16|bash=${BASH_VERSINFO[0]}.${BASH_VERSINFO[1]}|root=$ROOT|env=$ENV"
while IFS=$'\t' read -r id name; do
  n=$((n + 1)); f=$d/$id.log
  if ! [ -s "$f" ]; then none=$((none + 1)); echo "CHNK|feedback|$name|no log|exit=2"; A+=("CHNK|assert|$name|exit=2"); continue; fi
  h=$T/16; enc "$f" > "$h"; dec "$h" > "$T/b" || true; node "$js" text "$h" "$T/n" || rm -f "$T/n"
  x=$(sed -nE 's/^[^ ]+ ##\[error\]Process completed with exit code ([0-9]+)\..*/\1/p' "$f" | head -1)
  echo "CHNK|feedback|$name|base=16|digits=$(wc -c < "$h")|exit=${x:-0}|md5|$(q "$(m "$f")" "$(m "$T/b")")|sha2|$(q "$(s "$f")" "$(s "$T/b")")"
  if cmp -s "$f" "$T/b" && cmp -s "$f" "$T/n"; then eq=$((eq + 1)) r=0; else r=125 rc=125; fi; A+=("CHNK|assert|$name|exit=$r")
  # one digit changed, in the middle of the text: it is seen
  k=$(($(wc -c < "$h") / 2)); c=$(tail -c +$((k + 1)) "$h" | head -c 1); [ "$c" = 0 ] && c=1 || c=0
  { head -c $k "$h"; printf %s $c; tail -c +$((k + 2)) "$h"; } > "$T/x"; dec "$T/x" > "$T/y"; [ "$(s "$T/y")" != "$(s "$f")" ] && seen=$((seen + 1)); rm -f "$T"/*
done < <(jq -r '.jobs[] | select(.name | startswith("Runtime R") | not) | [.id, .name] | @tsv' "$d/jobs.json")
echo "--- end to start"; for ((i = n - 1; i >= 0; i--)); do echo "${A[i]}"; done
[ $rc = 0 ] && [ $none != 0 ] && rc=2; [ $n = 0 ] && rc=2; [ $seen = $((n - none)) ] || rc=125
echo "CHNK|feedback|one digit changed|!=$seen/$((n - none))"
echo "CHNK|assert|end to start|$n..1|md5+sha2|bash and Node.js|==$eq|!=$((n - none - eq))|no log=$none|exit=$rc"
rm -rf "$T"; exit $rc
