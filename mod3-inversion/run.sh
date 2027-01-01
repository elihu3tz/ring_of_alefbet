#!/bin/bash
# run.sh <older ymlc.pack> <its head> <check_pulses.pyaml> <out dir>: run.py on both packs; its lines held against cells.chnk in md5 and sha2.
# Runs inside the envelope (bash idles-fuses/ymlc.sh), whose code/ is the 64 pack. exit 0 every line ==, 125 one is !=.
set -uo pipefail; h=$(cd "$(dirname "$0")" && pwd -P) O=$4; mkdir -p "$O"
git init -q "$O/older" && git -C "$O/older" index-pack --stdin < "$1" > /dev/null && git -C "$O/older" -c advice.detachedHead=false checkout -q "$2" || exit 2
python3 "$h/run.py" "$O/older/code" "$PWD/code" "$3" | tee "$O/cells"; rc=${PIPESTATUS[0]}
if [ -f "$h/cells.chnk" ]; then for a in md5sum sha256sum; do x=$($a < "$h/cells.chnk" | cut -d' ' -f1) y=$($a < "$O/cells" | cut -d' ' -f1); [ "$x" = "$y" ] && q='==' || { q='!='; rc=125; }; echo "CHNK|feedback|cells|${a%sum}|$x$q$y"; done; fi
echo "CHNK|mod3-inversion|exit=$rc"; exit $rc
