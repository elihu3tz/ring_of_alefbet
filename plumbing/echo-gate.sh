#!/usr/bin/env bash
# echo-gate.sh: did the ring return? Compares two records of the newest ring echo on state, the line in echo.cells and the
# message of the commit that wrote it, through gate/post_gate.py, and asks that it is at most one hour old.
# exit 0 = open, the shot may go; 125 = closed. Reads only.
set -uo pipefail
W=$(mktemp -d); G="git -C $W/r"; now=${NOW:-$(date -u +%s)}; gate=${GATE:-gate/post_gate.py}
git init -q "$W/r" && $G fetch -q --depth=60 "$REPO_URL" refs/heads/state || { echo "CHNK|post.gate|exit=2|state"; exit 2; }
$G show FETCH_HEAD:echo.cells | grep '^echo=ring|' | tail -1 > "$W/line"
$G log --format=%s --grep='^echo: echo=ring|' -1 FETCH_HEAD | sed 's/^echo: //' > "$W/commit"
python3 "$gate" CHNK state:echo.cells "$W/line" "$W/commit"; rc=$?
[ $rc = 0 ] || exit $rc
utc=$(sed -n 's/.*|utc=//p' "$W/line"); t=$(date -u -d "$utc" +%s) || exit 2; age=$((now - t))
if [ $age -ge 0 ] && [ $age -le 3600 ]; then echo "CHNK|echo|ring|age=${age}s|open|root=\$elihu3tz|env=\$els"; exit 0; fi
echo "CHNK|echo|ring|age=${age}s|closed|root=\$elihu3tz|env=\$els"; exit 125
