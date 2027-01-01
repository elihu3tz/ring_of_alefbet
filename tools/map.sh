#!/usr/bin/env bash
# tools/map.sh — map the ring and its repos with git plumbing only.
# No checkout, no worktree, no index: hash-object, mktree, commit-tree, update-ref, ls-remote.
#
#   tools/map.sh <bare-dir> <base-commit> <letters.cells> <owner> <repo>...
#
# For each repo: ls-remote → map/refs/<repo>.refs (one "sha<TAB>ref" per line), and a
# submodule gitlink mods/<repo> pinned to that repo's HEAD. Adds map/letters.cells,
# map/repos.cells, .gitmodules and this script, on top of <base-commit>'s tree.
# Prints the new commit sha. It does not push; pushing is the owner's word.
set -euo pipefail
bare=$1; base=$2; letters=$3; owner=$4; shift 4
export GIT_DIR=$bare

blob_file() { git hash-object -w --no-filters "$1"; }
blob_str()  { printf '%s' "$1" | git hash-object -w --stdin; }

refs_tree="" ; mods_tree="" ; gitmodules="" ; repos="repo|head|refs|url"$'\n'
for r in "$@"; do
  url="https://github.com/$owner/$r.git"
  # here-strings, not pipes: a reader that stops early (grep -q, head) must not kill the writer under pipefail
  raw=$(git ls-remote "$url" 2>&1) && ok=1 || ok=0
  list=$(LC_ALL=C sort -k2 <<< "$raw")
  if [ "$ok" = 1 ] && grep -q $'\tHEAD$' <<< "$list"; then
    head=$(awk '$2=="HEAD"{print $1}' <<< "$list")
    n=$(grep -c . <<< "$list")
    mods_tree+="160000 commit $head"$'\t'"$r"$'\n'
    gitmodules+="[submodule \"mods/$r\"]"$'\n\t'"path = mods/$r"$'\n\t'"url = $url"$'\n'
  else
    # unreachable from here: record U with the error, keep going (missing is not false)
    head=U; n=U; list="U: ${raw:0:300}"
    echo "map: $r: U ($list)" >&2
  fi
  b=$(blob_str "$list"$'\n')
  refs_tree+="100644 blob $b"$'\t'"$r.refs"$'\n'
  repos+="$r|$head|$n|$url"$'\n'
done

t_refs=$(printf '%s' "$refs_tree" | git mktree)
t_mods=$(printf '%s' "$mods_tree" | git mktree)
t_map=$( { printf '100644 blob %s\tletters.cells\n' "$(blob_file "$letters")";
           printf '100644 blob %s\trepos.cells\n'   "$(blob_str "$repos")";
           printf '040000 tree %s\trefs\n' "$t_refs"; } | git mktree)
t_tools=$(printf '100755 blob %s\tmap.sh\n' "$(blob_file "$0")" | git mktree)

# keep everything of the base tree except the entries this script owns
root=$( { git ls-tree "$base" | grep -v -E $'\t(\\.gitmodules|map|mods|tools)$' || true;
          printf '100644 blob %s\t.gitmodules\n' "$(blob_str "$gitmodules")";
          printf '040000 tree %s\tmap\n'  "$t_map";
          printf '040000 tree %s\tmods\n' "$t_mods";
          printf '040000 tree %s\ttools\n' "$t_tools"; } | git mktree)

git commit-tree "$root" -p "$base" -m "map: ring and repos, by git plumbing only [skip ci]

repos: $*
letters: map/letters.cells; refs: map/refs/<repo>.refs; submodules: mods/<repo> at HEAD.
Built by tools/map.sh (hash-object, mktree, commit-tree; no checkout).

Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
