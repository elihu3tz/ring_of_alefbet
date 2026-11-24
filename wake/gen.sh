#!/usr/bin/env bash
# write wake.md (mermaid switch) onto each letter's branch as a new commit on top of its tip; no force, no rewrite
set -euo pipefail
cd /home/user/ring_of_alefbet
declare -A F=( [א]=8C077F8040570000 [ב]=8C0FFF0000570000 [ח]=8C3FFF0080570000 [ט]=8C477F8040570000 [כ]=8C577F8040570000 [מ]=8C677F8040570000 [נ]=8C6FFF0000570000 [ס]=8C7701FE01570000 [ע]=8C7F0FF008570000 [פ]=8C87FF0000570000 [ר]=8C9F7F8040570000 [ש]=8CA77F8040570000 [ת]=8CAF7F8040570000 [tn]=8CCF01FE01570000 )
declare -A P=( [א]=1 [ב]=2 [ח]=8 [ט]=9 [כ]=11 [מ]=13 [נ]=14 [ס]=15 [ע]=16 [פ]=17 [ר]=20 [ש]=21 [ת]=22 [tn]=26 )
for L in א ב ח ט כ מ נ ס ע פ ר ש ת tn; do
  hex=${F[$L]}; rows=(); pix=""
  for i in 0 1 2 3 4 5 6 7; do b=$((16#${hex:$((i*2)):2})); r=$(printf '%08d' "$(echo "obase=2;$b" | bc)"); rows+=("$r"); pix+="$(printf '%02d' $i) ${r//1/■}"$'\n'; done
  pix=${pix//0/□}; pix=$(echo "$pix" | sed -E 's/^□(□)? /0\1 /; s/^□([0-9]) /0\1 /')
  sb=$(printf '%02X' $((0x80|P[$L])))
  reg=$(printf '%02X' $(( (0x22<<2)|3 )))   # FRAME = T
  cat > /tmp/wake.$$.md <<MD
# wake · $L

CHNK|ל|wake|switch|frame $hex; offline → wake → online; queued until the computer is reachable

\`\`\`mermaid
stateDiagram-v2
    direction LR
    state "OFFLINE<br/>switch ${rows[2]}" as OFFLINE
    state "WAKE<br/>tel#58;///8C$(printf '%02X' $((16#${hex:2:2})))<br/>frame $hex" as WAKE
    state "ONLINE<br/>NOT switch ${rows[3]}" as ONLINE
    [*] --> OFFLINE
    OFFLINE --> WAKE: ל 10001100
    WAKE --> ONLINE: AND 01010111 import is kit
    ONLINE --> OFFLINE: computer_unreachable
    ONLINE --> [*]: reply tel#58;///${sb}F8${reg}
\`\`\`

\`\`\`
$(for i in 0 1 2 3 4 5 6 7; do echo "$(printf '%02d' $i) ${rows[$i]}"; done)
\`\`\`

reply in one line: \`tel:///${sb}F8<byte>\` (registry byte = id6·truth2; FRAME=T is \`$reg\`)
MD
  tip=$(git rev-parse "refs/remotes/all/$L")
  blob=$(git hash-object -w /tmp/wake.$$.md)
  export GIT_INDEX_FILE=/tmp/idx.$$; git read-tree "$tip"; git update-index --add --cacheinfo 100644,"$blob",wake.md
  tree=$(git write-tree); unset GIT_INDEX_FILE; rm -f /tmp/idx.$$
  c=$(git commit-tree "$tree" -p "$tip" -m "ל → $L: wake.md, mermaid switch offline → wake → online (frame $hex)

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
Claude-Session: https://claude.ai/code/session_01Hk3Nrxj89Q16H55azPaCvx")
  echo "$L $tip -> $c"
  echo "$c:refs/heads/$L" >> $1
done
rm -f /tmp/wake.$$.md
