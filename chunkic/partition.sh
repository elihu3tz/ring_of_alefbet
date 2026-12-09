# chunkic · partition(data, size=256) as git plumbing, no python source:
# each slice becomes a git blob (git stores it zlib-deflated); prints: offset length blob
# run: sh partition.sh <file> <git-dir> [size]
f="$1"; gd="$2"; size="${3:-256}"
n=$(wc -c < "$f"); off=0
while [ "$off" -lt "$n" ]; do
  len=$size; [ $((off + len)) -gt "$n" ] && len=$((n - off))
  id=$(dd if="$f" bs=1 skip="$off" count="$len" 2>/dev/null | git --git-dir="$gd" hash-object -w --stdin)
  printf '%s %s %s\n' "$off" "$len" "$id"
  off=$((off + len))
done
