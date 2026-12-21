#!/usr/bin/env bash
set -euo pipefail
git init -q p && cd p
git config user.name "ring-wake"
git config user.email "41898282+github-actions[bot]@users.noreply.github.com"
url="https://x-access-token:${GH_TOKEN}@github.com/${REPO}.git"

echo_back() {   # append one line to echo.cells on state; GitHub's token push starts no new run
  for try in 1 2 3; do
    git fetch -q --depth=1 "$url" "+refs/heads/state:refs/heads/state"
    s=$(git rev-parse refs/heads/state)
    { git show "$s:echo.cells" 2>/dev/null || echo "# echo.cells — one line per pulse, written back by wake.yml (append only)"; echo "$1"; } > ../echo.cells
    b=$(git hash-object -w ../echo.cells)
    t=$( { git ls-tree "$s" | grep -v $'\techo.cells$' || true; printf '100644 blob %s\techo.cells\n' "$b"; } | git mktree )
    c=$(git commit-tree "$t" -p "$s" -m "echo: $1")
    if git push -q "$url" "$c:refs/heads/state"; then echo "CHNK|echo|guard|back|T|${c:0:7}"; return 0; fi
    sleep 2
  done
  echo "CHNK|echo|guard|back|U|push failed three times"
}

git fetch -q --depth=1 "$url" "$GITHUB_SHA"
line=$( (git show "$GITHUB_SHA:fire.cells" 2>/dev/null || true) | grep '^fire=' | tail -1 || true)
if [ -z "$line" ]; then echo "CHNK|wake|state|idle|U|no fire line"; exit 0; fi
prev=""
if git fetch -q --depth=1 "$url" "$BEFORE" 2>/dev/null; then
  prev=$( (git show "$BEFORE:fire.cells" 2>/dev/null || true) | grep '^fire=' | tail -1 || true)
fi
if [ "$line" = "$prev" ]; then echo "CHNK|wake|state|idle|U|fire line unchanged"; exit 0; fi
field() { echo "$line" | tr '|' '\n' | sed -n "s/^$1=//p" | head -1; }
t=$(field fire); f=$(field from); vin=$(field v)
case "$vin" in T) v=F;; F) v=T;; *) v=U;; esac
station() {   # the ref that holds letter $1: its agent head, else its branch, else nothing
  for ref in "refs/agents/$1/head" "refs/heads/$1"; do
    if git fetch -q --depth=1 "$url" "+$ref:$ref" 2>/dev/null; then echo "$ref"; return 0; fi
  done
  return 1
}
if ! tref=$(station "$t"); then
  echo "CHNK|$t|$f|hop|in=$vin|out=U|no agent head and no branch: carried, silent"
  echo_back "echo=$t|from=$f|in=$vin|out=U|carried|by=${GITHUB_SHA:0:7}|utc=$(date -u +%FT%TZ)"
  exit 0
fi
head=$(git rev-parse "$tref"); tree=$(git rev-parse "$tref^{tree}")
par=(-p "$head")
if fref=$(station "$f"); then par+=(-p "$(git rev-parse "$fref")"); fi
out=$(GIT_AUTHOR_NAME="$t" git commit-tree "$tree" "${par[@]}" -m "pulse: $f → $t, in=$vin out=$v, by push ${GITHUB_SHA:0:7}")
git push -q "$url" "$out:$tref"
echo "CHNK|$t|$f|hop|in=$vin|out=$v|$tref|${head:0:7} -> ${out:0:7}"
echo_back "echo=$t|from=$f|in=$vin|out=$v|pulse=${out:0:7}|by=${GITHUB_SHA:0:7}|utc=$(date -u +%FT%TZ)"
