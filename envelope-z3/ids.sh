#!/bin/bash
# ids.sh <git dir>: the ids that the owner's observation names in this repository: each blob at its path, each commit after its parent, each run and job.
# exit: 0 every one ==, 125 one of them !=.
set -uo pipefail
export GIT_DIR=$1; rc=0; n=0
eq() { n=$((n + 1)); if [ "$2" = "$3" ]; then echo "CHNK|ids|$1|$2|=="; else echo "CHNK|ids|$1|$2|!=|$3"; rc=125; fi; }
before=df0e4f510badf0802bf90a42fc8b8f3081b0af06 add=e28a873197130d08bc4c09693d51ca8c8673c946 after=2fbf8d70cab97ab258bc4552b3627f7891e803a9
eq 'commit|adding|parent' "$(git rev-parse "$add^")" "$before"
eq 'commit|after|parent' "$(git rev-parse "$after^")" "$add"
eq 'std/anchors/n.mos|before' "$(git ls-tree "$before" std/anchors/n.mos | wc -l)" 0
eq 'std/anchors/n.mos|added' "$(git diff-tree -r --name-status --no-commit-id "$add" | tr '\t' ' ')" 'A std/anchors/n.mos'
while read -r p b; do eq "blob|$p" "$(git rev-parse "$after:$p")" "$b"; done <<'IDS'
std/anchors/n.mos b0ec0b0e93c447e606d99c7033d96f8fbb802b15
idles-fuses/hub/gitblob.gitignore 0db298cda8add98f4441a92cfa0e697e953c5fc1
idles-fuses/hub/githistory.gitblob d474055c1a6b0467d525e2d2d87959532f80c580
idles-fuses/hub/fields.py c5cb1b08169b9482be7853252d200571e6303300
idles-fuses/hub/idles_ring.jl 37a1d0cae00f46e10841b57a33cea7b0db0201b1
IDS
api() { curl -fsS --retry 2 -H "Authorization: Bearer $GH_TOKEN" -H 'Accept: application/vnd.github+json' "https://api.github.com/repos/$GITHUB_REPOSITORY/actions/$1"; }
while read -r j run attempt sha; do
  eq "job|$j|run.attempt|commit" "$(api "jobs/$j" | python3 -c 'import json,sys; d=json.load(sys.stdin); print("%d.%d|%s|%s" % (d["run_id"], d["run_attempt"], d["head_sha"], d["status"]))')" "$run.$attempt|$sha|completed"
done <<IDS
162048369482 52388977781 1 $before
162057808942 52391754012 1 $after
162088904584 52391754012 2 $after
162092637660 52391754012 3 $after
162093035921 52391754012 3 $after
IDS
echo "CHNK|ids|checked=$n|exit=$rc"; exit $rc
