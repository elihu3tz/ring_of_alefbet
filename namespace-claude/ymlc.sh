#!/bin/bash
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P) || exit 2
script=$(realpath "$1") || exit 2
head=$(cat "$here/ymlc.pack.head"); W=$(mktemp -d)/elihu3tz.ymlc
git init -q "$W" && git -C "$W" index-pack --stdin < "$here/ymlc.pack" >/dev/null \
  && git -C "$W" -c advice.detachedHead=false checkout -q "$head" || { echo "CHNK|shell|ymlc.pack|unreadable|exit=2"; exit 2; }
export ROOT="@elihu3tz" NAMESPACE=elihu3tz ENV=.els YMLC_PACK_HEAD="$head"
cd "$W" || exit 2
echo "CHNK|shell|ymlc.pack|sha256=$(sha256sum < "$here/ymlc.pack" | cut -c1-64)|head=$head|root=$ROOT|env=$ENV|cwd=$(basename "$PWD")"
bash --noprofile --norc -eo pipefail "$script"; rc=$?
echo "CHNK|shell|ymlc.pack|exit=$rc"
exit $rc
