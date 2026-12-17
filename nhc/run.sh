#!/usr/bin/env bash
# chunkic.nhc · three modes. CHUNKIC.dyn accepts only --no-bytes / --records-only,
# so the modes map onto those; nothing here reads, loads or writes outside this folder.
#   bash run.sh --preview glibc     preview: records only, no file reads
#   bash run.sh --local             local runtime: records + Hebrew prose
#   bash run.sh --local --go        local runtime + Go verification of every record
set -euo pipefail
export LC_ALL=C.UTF-8
cd -- "$(dirname -- "$0")"
cp CHUNKIC.dyn .CHUNKIC.hs
trap 'rm -f .CHUNKIC.hs' EXIT
case "${1:-} ${2:-}" in
  "--preview glibc"|"--preview ") echo "CHNK|guard|GLIBC|preview|CHUNKIC.dyn|T|runghc --no-bytes --records-only"
                                 runghc .CHUNKIC.hs --no-bytes --records-only ;;
  "--local ")                    runghc .CHUNKIC.hs --no-bytes ;;
  "--local --go")                runghc .CHUNKIC.hs --no-bytes --records-only | go run go/verify.go ;;
  *) echo "usage: bash run.sh --preview glibc | --local | --local --go" >&2; exit 2 ;;
esac
