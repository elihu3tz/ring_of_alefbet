#!/usr/bin/env bash
# ma-pack.sh — wrap what wires in from MA as a git packfile (zlib objects) + a zlib-enveloped manifest line.
# Usage: ma-pack.sh <repo-url> <out-dir> <seen-file>
#   picks refs MA writes: refs/heads/keep/{ma,gitbee}-*, refs/notes/{ma,gitbee}-*, refs/heads/ma/*
#   for each ref tip not in <seen-file>: pack only its new objects (rev-list --objects tip --not main ma-anchor),
#   verify with git index-pack (inflates every zlib object and rechecks its SHA-1), write
#   <out>/<safe-ref>/<tip>.pack + .idx, and one manifest line, also stored as a git loose object (= zlib envelope).
set -euo pipefail
url=$1 out=$2 seen=$3
b=$(mktemp -d); git init -q --bare "$b"; touch "$seen"; mkdir -p "$out"
G() { git -C "$b" "$@"; }
mapfile -t lines < <(git ls-remote "$url" | awk '$2 ~ /^refs\/heads\/keep\/(ma|gitbee)-|^refs\/notes\/(ma|gitbee)-|^refs\/heads\/ma\// {print $1" "$2}' | sort -k2)
base=$(git ls-remote "$url" refs/heads/main | cut -f1)
G fetch -q --depth=1 "$url" "refs/heads/main:refs/base/main" || true
n=0
for l in "${lines[@]}"; do
  tip=${l%% *} ref=${l#* }
  grep -q "^$tip $ref\$" "$seen" && continue
  G fetch -q "$url" "$ref:refs/in/x" || { echo "U $ref fetch"; continue; }
  safe=$(printf '%s' "$ref" | sed 's|^refs/||; s|[^A-Za-z0-9._-]|_|g'); mkdir -p "$out/$safe"
  not=$(G rev-parse -q --verify refs/base/main || true)
  objs=$(G rev-list --objects "$tip" ${not:+--not $not} | wc -l)
  G rev-list --objects "$tip" ${not:+--not $not} | G pack-objects -q --stdout > "$out/$safe/$tip.pack"
  if git index-pack -o "$out/$safe/$tip.idx" "$out/$safe/$tip.pack" >/dev/null 2>&1; then v=T; else v=F; fi
  bytes=$(wc -c < "$out/$safe/$tip.pack"); s256=$(sha256sum "$out/$safe/$tip.pack" | cut -d' ' -f1)
  psha=$(tail -c 20 "$out/$safe/$tip.pack" | od -An -tx1 | tr -d ' \n')
  line="{\"ref\":\"$ref\",\"tip\":\"$tip\",\"objects\":$objs,\"bytes\":$bytes,\"pack_sha1\":\"$psha\",\"pack_sha256\":\"$s256\",\"zlib_verified\":\"$v\",\"utc\":\"$(date -u +%FT%TZ)\"}"
  env=$(printf '%s\n' "$line" | G hash-object -w --stdin)       # the manifest line as a git loose object = zlib("blob N\0"+line)
  cp "$b/objects/${env:0:2}/${env:2}" "$out/$safe/$tip.manifest.zlib"
  printf '%s\n' "$line" > "$out/$safe/$tip.manifest.json"
  printf '%s %s\n' "$tip" "$ref" >> "$seen"
  echo "$v $ref $tip objects=$objs bytes=$bytes envelope=$env"; n=$((n+1))
  G update-ref -d refs/in/x
done
echo "packed $n"
