#!/bin/bash
# hour.sh: one hour, from either root. tsc envelope -> Node.jl -> pyaml (hour.py). On .els the workflow sets the paths.
set -u
export PLUMB=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd -P)
: "${STATE:=$PLUMB/../..}" "${ENVELOPE:=$STATE/ymlc}"; export STATE ENVELOPE PYTHONDONTWRITEBYTECODE=1
js=$(mktemp -d); tsc -p "$PLUMB/tsconfig.json" --outDir "$js"; echo "CHNK|tsc|run.ts|exit=$?"
node "$js/run.js"; rc=$?; rm -rf "$js"; exit $rc
