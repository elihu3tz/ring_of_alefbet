#!/usr/bin/env bash
# mount.sh: every distinct *.mos and *.mos.fet on the branches of the namespace -> .els/mos/<blob>, read from git blobs.
# root @elihu3tz, cwd elihu3tz.ymlc. No checkout; nothing is executed or written back.
# Usage: mount.sh <repo url>   -> .els/mos/ and .els/mos.tsv (blob<TAB>path), ring order = path order.
set -euo pipefail
ELS=${ELS:-.els}; export GIT_DIR=$PWD/$ELS/ns.git LC_ALL=C; mkdir -p "$ELS/mos"
git init -q --bare "$GIT_DIR"; git config core.quotePath false
git config remote.origin.url "$1"; git config remote.origin.promisor true; git config remote.origin.partialclonefilter blob:none
git fetch -q --no-tags --depth=1 --filter=blob:none origin '+refs/heads/*:refs/heads/*'
git for-each-ref --format='%(refname)' refs/heads | while read -r r; do git ls-tree -r "$r"; done |
  awk -F'\t' '$2 ~ /\.mos(\.fet)?$/ {split($1,a," "); print a[3] "\t" $2}' | sort -u | sort -t$'\t' -k1,1 -u | sort -t$'\t' -k2,2 > "$ELS/mos.tsv"
cut -f1 "$ELS/mos.tsv" | xargs -P 8 -I{} sh -c 'git cat-file blob "$1" > "$2/mos/$1"' _ {} "$ELS"
echo "CHNK|mos-tpu|mount|refs=$(git for-each-ref refs/heads | wc -l)|mos=$(wc -l < "$ELS/mos.tsv")|exit=0"
