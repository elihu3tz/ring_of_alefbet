#!/bin/tcsh -f
# Read-only workflow; run from an imported repository.
# FETCH here means reading an object locally, not contacting a remote.
set target = refs/k3/helper
echo "FETCH_BEFORE"
git show ${target}:BEFORE/plugin.ctx
if ( $status != 0 ) exit 1
echo "FETCH_AFTER"
git show ${target}:AFTER/plugin.ctx
if ( $status != 0 ) exit 1
echo "XOR"
git show ${target}:DELTA/xor.reg
if ( $status != 0 ) exit 1
echo "VERIFY_DELTA / AND"
git show ${target}:HELPER/verify.py | python3 - "$target"
if ( $status != 0 ) exit 1
echo "COMMIT_STATE (already recorded; no write)"
git show ${target}:IDLE/state.json
if ( $status != 0 ) exit 1
echo "RETURN_IDLE"
