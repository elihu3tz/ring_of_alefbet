#!/bin/bash
# build.sh NAME FILE=PATH...: joins each FILE, known in the namespace as PATH, in NAME/gitnote by its sha1, and keeps in NAME/record what chain.sh has to meet.
# WITH: a field of the owner's choice in the gitnote, such as the run.
# record: one row for each file, the gitnote first (name sha1 sha3 sha2 md5), then the sha256 of all of them in that order.
set -euo pipefail; D=$(cd "$(dirname "$0")" && pwd)/$1; mkdir -p "$D"; shift; ids=(); all=("$D/gitnote")
for a; do f=${a%%=*} p=${a#*=}; ids+=("$(git hash-object --no-filters "$f")"); all+=("$f"); echo "CHNK|gitnote|join|$p|sha1=${ids[-1]}|${WITH:+$WITH|}root=\$elihu3tz|env=\$els"; done > "$D/gitnote"
row(){ echo "$1 $(git hash-object --no-filters "$2") $(openssl dgst -sha3-256 -r "$2" | cut -c1-64) $(sha256sum < "$2" | cut -c1-64) $(md5sum < "$2" | cut -c1-32)"; }
{ row gitnote "$D/gitnote"; for a; do row "${a#*=}" "${a%%=*}"; done; echo "sha256 $(cat "${all[@]}" | sha256sum | cut -c1-64)"; } > "$D/record"
