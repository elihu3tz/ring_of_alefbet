#!/usr/bin/env bash
# mount.sh <repo url> <git dir> <commit>: the mount of mos-tpu/mount.sh, and on it C.marshal and F as yml, ymlc, py and pyc.
# Owner, 2026-12-30T19:57:58Z: "בצע mount על הTPU". Order of the hashes, 2026-12-23: "אם יוצא מעגל אז על כולו בצע sha1 ואז עם הmount השלם sha256" (mos-tpu/mos_tpu.py).
# That the mount holds these five beside the mos is Claude's reading. Read from git blobs; nothing in them is executed or written back.
set -euo pipefail
ELS=${ELS:-.els}; here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd); export LC_ALL=C
ELS=$ELS bash "$here/../mos-tpu/mount.sh" "$1"
for f in els-model/{C.marshal,F.py,F.pyc} yml-ymlc/{F.yml,F.ymlc}; do
  i=$(git --git-dir="$2" rev-parse "$3:$f"); git --git-dir="$2" cat-file blob "$i" > "$ELS/mos/$i"; test "$(git hash-object --no-filters "$ELS/mos/$i")" = "$i"
  printf '%s\t%s\n' "$i" "$f" >> "$ELS/mos.tsv"; echo "CHNK|mos-tpu|mount|$f|blob=$i|root=\$elihu3tz|env=\$els"
done
sort -t$'\t' -k2,2 -o "$ELS/mos.tsv" "$ELS/mos.tsv"
echo "CHNK|mos-tpu|mount|cores=$(wc -l < "$ELS/mos.tsv")|exit=0"
