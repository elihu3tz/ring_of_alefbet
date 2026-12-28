#!/bin/bash
# hour.sh, source of hour.shc (shc -r -f hour.sh -o hour.shc): one hour, from either root. tsc envelope -> Node.jl -> pyaml (hour.py). On .els the workflow sets the paths.
set -u
export PLUMB="${PLUMB:-$(cd "$(dirname "$0")" && pwd -P)}"   # preset where the folder keeps no execute bit
: "${STATE:=$PLUMB/../..}" "${ENVELOPE:=$STATE/ymlc}"; export STATE ENVELOPE PYTHONDONTWRITEBYTECODE=1
js=$(mktemp -d); tsc -p "$PLUMB/tsconfig.json" --outDir "$js"; echo "CHNK|tsc|run.ts|exit=$?"
node "$js/run.js"; rc=$?; rm -rf "$js"; exit $rc
