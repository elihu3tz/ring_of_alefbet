#!/bin/bash
# mount-tpu.sh: opens the ymlc envelope, mounts its mos read-only, puts every mos on one core of the ring, and closes the mount again.
# KEEP=1 leaves the mount open. PY names a python with jax; without it a venv is made once per machine.
set -uo pipefail
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P); top=$(dirname "$here")
export ENVELOPE=${ENVELOPE:-$top/ymlc} ELS=${ELS:-/tmp/plumbing-tpu/.els}; export MOS_MOUNT=$ELS/mos OUT=$ELS/out
act=${PLUMB:-$top/repo/plumbing}/activate.sh
if [ -z "${PY:-}" ]; then
  PY=/tmp/plumbing-tpu/venv/bin/python
  "$PY" -c 'import jax' 2>/dev/null || { python3 -m venv /tmp/plumbing-tpu/venv && "$PY" -m pip install -q --disable-pip-version-check jax==0.12.2 numpy; }
  "$PY" -c 'import jax' 2>/dev/null || { echo "CHNK|mos-tpu|jax|exit=2|communicated"; exit 2; }
fi
want=$(python3 -c 'import json,sys;print(json.load(open(sys.argv[1]))["pack_sha256"])' "$ENVELOPE/manifest.json")
[ "$(sha256sum < "$ENVELOPE/ymlc.pack" | cut -d' ' -f1)" = "$want" ] || { echo "CHNK|mos-tpu|ymlc.pack|sha2|!=|exit=125"; exit 125; }
mountpoint -q "$MOS_MOUNT" || bash "$act" mount | sed 's/|[TFU]$//'
mountpoint -q "$MOS_MOUNT" || { echo "CHNK|mos-tpu|mount|exit=32"; exit 32; }
"$PY" "$here/mos_tpu.py" "$MOS_MOUNT" "$ENVELOPE/manifest.json" "${LOG:-$here/mos-tpu.chnk}"; rc=$?
[ "${KEEP:-0}" = 1 ] || bash "$act" unmount
exit $rc
