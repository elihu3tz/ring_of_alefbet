#!/bin/bash
# ymlc.sh: ymlc.pack as the system shell. Usage: bash ymlc.sh <script>   (GitHub Actions: shell: bash idles-fuses/ymlc.sh {0})
# Opens the ymlc.pack beside this file (git packfile, every object checked by its sha1), checks out ymlc.pack.head into
# elihu3tz.ymlc and runs <script> there. root=@elihu3tz | namespace=elihu3tz | shell=.ymlc | env=.els (gate/channel.x).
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
