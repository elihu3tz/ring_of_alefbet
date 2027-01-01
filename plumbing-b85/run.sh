#!/usr/bin/env bash
# run.sh <repo> <els> <out>: the chain in base 85 -> msb.ll (LLVM IR, Zig 0.14.1) -> a library made of that IR -> the reading. The IR is kept only at exit 0.
set -euo pipefail
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P); repo=$(realpath "$1"); els=$(realpath "$2"); mkdir -p "$3"; out=$(realpath "$3"); W=$(mktemp -d); trap 'rm -rf "${W:?}"' EXIT
zig=${ZIG:-zig}; export ZIG_GLOBAL_CACHE_DIR=$W/g ZIG_LOCAL_CACHE_DIR=$W/c; T="-target x86_64-linux-gnu -mcpu=baseline"
cp "$here/msb.zig" "$W/"; rc=0
{ python3 -B "$here/chain.py" build "$repo" "$els" "$W/chain.b85"
  $zig build-obj "$W/msb.zig" $T -O ReleaseSmall -fPIC -fstrip -fno-emit-bin -femit-llvm-ir="$W/msb.ll"
  $zig cc $T -shared -w -o "$W/msb.so" "$W/msb.ll"
  python3 -B "$here/chain.py" read "$repo" "$els" "$W/msb.so" "$W/chain.b85" || rc=$?; exit $rc; } | tee "$out/run.chnk" || rc=$?
[ $rc = 0 ] || { echo "CHNK|plumbing-b85|ir|keep|msb.ll|U|NOT(kept) exit=$rc"; exit 125; }
cp "$W/msb.ll" "$here/msb.zig" "$out/"
python3 -B "$here/chain.py" wrap "$here/spec.chnk" "$out/run.chnk" "$out/msb.ll" "$out/plumbing-b85.ymlc"
