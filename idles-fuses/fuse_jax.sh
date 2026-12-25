#!/bin/bash
# fuse_jax.sh: the fuse network on JAX, run in the ymlc.pack shell (env=.els) on the eight blobs of the pack.
# Usage: [PYTHON=python3] bash fuse_jax.sh [tpu|cpu|gpu]     default tpu, strict: no such platform -> STOP, exit 2
# CHNK lines on stdout, messages of JAX on stderr. Exit: 0 all T, 2 otherwise.
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P) || exit 2
export FUSE_HERE="$here" FUSE_PLATFORM="${1:-tpu}" PYTHON="${PYTHON:-python3}"
script=$(mktemp) || exit 2
trap 'rm -f "$script"' EXIT
cat > "$script" <<'IN'
cmp code/fuse_machine_tpu.py "$FUSE_HERE/fuse_machine_tpu.py" || { echo "CHNK|STOP|fuse machine of the pack differs"; exit 2; }
"$PYTHON" "$FUSE_HERE/fuse_jax.py" --blobs blobs --platform "$FUSE_PLATFORM"
IN
bash "$here/ymlc.sh" "$script"
