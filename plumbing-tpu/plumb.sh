#!/usr/bin/env bash
# plumb.sh: commits and hashes of the three mos of mount-links, git plumbing only, 3 parallel actions.
# Owner, 2026-12-23 18:42Z: "אמת בmd5 במקום sha256 כל קישור ואז לבר ביניהם ואמת בsha2 חיבור כל זוג
# אם יוצא מעגל אז על כולו בצע sha1 ואז עם הmount השלם sha256
# אם לא ניתן לאמת בmd5 אז נסה בsha3 ועליו sha1 לפני ואז md5 יתחבר בשבירה"
# No checkout, no worktree, no push: trees are written from a private index per action.
#   GIT_DIR=<bare> plumb.sh one <1|2|3> <base>   -> prints the commit id of that action
#   GIT_DIR=<bare> plumb.sh all <base>           -> the 3 actions in parallel, then close; prints "c1 c2 c3 close"
# Files are written under $ELS (default .els). Dates are fixed, so the ids are the same on every machine.
set -euo pipefail
ELS=${ELS:-.els}; PY=${PY:-$(command -v python3 || command -v python)}
N=(els.mos els.mos.fet mos.fet.mos)
export GIT_AUTHOR_NAME=elihu3tz GIT_AUTHOR_EMAIL=elihu3tz@users.noreply.github.com GIT_AUTHOR_DATE=2026-12-26T11:43:39Z
export GIT_COMMITTER_NAME=$GIT_AUTHOR_NAME GIT_COMMITTER_EMAIL=$GIT_AUTHOR_EMAIL GIT_COMMITTER_DATE=$GIT_AUTHOR_DATE

commit() { # commit <index> <base> <message> <parents> <path=file>...
  local idx=$1 base=$2 msg=$3 par=$4 p; shift 4
  rm -f "$idx"; GIT_INDEX_FILE=$idx git read-tree "$base"
  for p in "$@"; do
    printf '100644 blob %s\t%s\n' "$(git hash-object -w --stdin < "${p#*=}")" "${p%%=*}"
  done | GIT_INDEX_FILE=$idx git update-index --index-info
  # shellcheck disable=SC2086
  printf '%s\n' "$msg" | git commit-tree "$(GIT_INDEX_FILE=$idx git write-tree)" $par
}
mount() { mkdir -p "$ELS/mount-links" "$ELS/out"; git cat-file blob "$2:mount-links/${N[$1-1]}" > "$ELS/mount-links/${N[$1-1]}"; }
one() { # one <i> <base>
  local n=${N[$1-1]} m="$ELS/mount-links/${N[$1-1]}" o="$ELS/out/$1.chnk"
  mount "$1" "$2"
  "$PY" -I "$HERE/hashes.py" link "$1" "$m" > "$o"
  commit "$ELS/$1.idx" "$2" "$(cat "$o")" "-p $2" "plumbing-tpu/out/$1.chnk=$o"
}
close() { # close <base> <c1> <c2> <c3>
  local i o="$ELS/out/close.chnk" a=()
  for i in 1 2 3; do mount $i "$1"; git cat-file blob "${@:$i+1:1}:plumbing-tpu/out/$i.chnk" > "$ELS/out/$i.chnk"; a+=("plumbing-tpu/out/$i.chnk=$ELS/out/$i.chnk"); done
  "$PY" -I "$HERE/hashes.py" close "$ELS/mount-links/${N[0]}" "$ELS/mount-links/${N[1]}" "$ELS/mount-links/${N[2]}" > "$o"
  commit "$ELS/close.idx" "$1" "CHNK|plumbing|close|parents=3"$'\n\n'"$(cat "$o")" "-p $2 -p $3 -p $4" "${a[@]}" "plumbing-tpu/out/close.chnk=$o"
}
HERE=$(cd "$(dirname "$0")" && pwd); mkdir -p "$ELS"
case $1 in
  one) one "$2" "$3" ;;
  close) close "$2" "$3" "$4" "$5" ;;
  all) for i in 1 2 3; do one $i "$2" > "$ELS/$i.id" & pid[$i]=$!; done
       for i in 1 2 3; do wait "${pid[$i]}"; done
       c=("$(cat "$ELS/1.id")" "$(cat "$ELS/2.id")" "$(cat "$ELS/3.id")")
       echo "${c[@]} $(close "$2" "${c[@]}")" ;;
esac
