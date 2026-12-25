#!/bin/bash
# arcs.sh, source of arcs.shc: joins the fuses and the REST arc 444 -> 447 -> 444 in the ymlc.pack shell, compiled files only.
# Usage: [PYTHON=python3.13] pyc/arcs.shc [tpu|cpu|gpu]   with a platform: the fuse network on JAX too, strict
# Build: bash build_pyc.sh. Exit: 0 all T, 2 otherwise.
here=$(cd "$(dirname "$0")" && pwd -P) || exit 2
export PYC="$here" PLATFORM="$1" PYTHON="${PYTHON:-python3}"
script=$(mktemp) || exit 2
trap 'rm -f "$script"' EXIT
cat > "$script" <<'IN'
rc=0
"$PYTHON" -I "$PYC/arc_rest.pyc" 444 447 --blobs blobs || rc=2
if [ -n "$PLATFORM" ]; then "$PYTHON" -I "$PYC/fuse_jax.pyc" --blobs blobs --platform "$PLATFORM" || rc=2; fi
exit $rc
IN
bash "$here/../ymlc.sh" "$script"
