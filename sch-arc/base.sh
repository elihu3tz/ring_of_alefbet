#!/bin/bash
# base.sh <dir> <file>...: what stands at one base of the arc, "file md5 sha2" per line
set -eu
d=$1; shift
for f in "$@"; do echo "$f $(md5sum < "$d/$f" | cut -c1-32) $(sha256sum < "$d/$f" | cut -c1-64)"; done
