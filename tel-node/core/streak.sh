#!/usr/bin/env bash
# streak.sh: how many times in a row the gate of the 44 cases returned 0, read from the run history of this workflow and not from a file.
# Owner, 2026-12-29T01:22:53Z: סמן כ״experiment only" ואם יש הצלחה 3 פעמים ברצף זה יהפוך לקבוע
# The gate step ends with what post_gate returned, so its conclusion is success only for returned=0. Anything else, or no gate step, ends the streak.
# Env: RETURNED (this run), STEP (name of the gate step), WORKFLOW, BRANCH, GH_TOKEN. The file mark holds the runs that made it permanent.
set -u
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P); api="repos/$GITHUB_REPOSITORY/actions"
n=0; ids=; h=0
if [ "${RETURNED:-}" = 0 ]; then
  n=1; ids="$GITHUB_RUN_ID.$GITHUB_RUN_ATTEMPT"
  runs=$(gh api "$api/workflows/$WORKFLOW/runs?branch=$BRANCH&per_page=20" --jq '.workflow_runs[]|"\(.id) \(.run_attempt)"') || h=$?
  while read -r id last; do
    [ -n "$id" ] || continue
    for ((a = last; a >= 1; a--)); do
      [ "$id" = "$GITHUB_RUN_ID" ] && [ "$a" -ge "$GITHUB_RUN_ATTEMPT" ] && continue
      c=$(gh api "$api/runs/$id/attempts/$a/jobs" --jq "[.jobs[].steps[]?|select(.name==\"$STEP\")|.conclusion]|first // \"absent\"") || { h=$?; break 2; }
      [ "$c" = success ] || break 2
      n=$((n + 1)); ids="$ids,$id.$a"; [ "$n" -lt 10 ] || break 2
    done
  done <<< "$runs"
fi
mark="experiment only"; if [ -s "$here/mark" ] || [ "$n" -ge 3 ]; then mark="קבוע"; fi
echo "CHNK|$mark|cases|returned=${RETURNED:-2}|streak=$n/3|runs=${ids:-none}|history=$h|exit=0"
