#!/bin/tcsh -f
# namespace: @elihu3tz
# root: $elihu3tz
# environment: .els
# ident: 8
# Runs els_ymlc.pymlc (unchanged) against plumbing-grid.els.x-fet.tcsml (read only, not mounted).

set noglob
if ( ! $?ROOT || ! $?ELS_ENV ) exit 2
if ( "$ROOT" != '$elihu3tz' || "$ELS_ENV" != ".els" ) exit 2

set prog = grid/els_ymlc.pymlc
set grid = grid/plumbing-grid.els.x-fet.tcsml
set out  = out/els_ymlc.yaml
mkdir -p out

echo "CHNK|frame|tcsh|$tcsh"
echo "CHNK|root|$ROOT"
echo "CHNK|environment|$ELS_ENV"
echo "CHNK|cwd|$cwd"
sha256sum $prog $grid
if ( $status != 0 ) exit 2

set grid_head = `grep -a -m1 -o '<source .*head_sha="[0-9a-f]*"' $grid | sed 's/.*head_sha="//;s/"//'`
echo "CHNK|grid|head_sha|$grid_head"

python3 -I $prog > $out
set rc = $status
echo "CHNK|els_ymlc|exit=$rc"
if ( $rc != 0 ) exit $rc

set commit = `awk '$1=="commit:"{print $2; exit}' $out`
echo "CHNK|els_ymlc|commit|$commit"
echo "CHNK|els_ymlc|git_blob_verified|`grep -c 'git_blob_verified: T' $out`"
echo "CHNK|els_ymlc|byte_comparison|`grep -c 'byte_comparison: T' $out`"
sha256sum $out
if ( "$grid_head" != "$commit" ) then
    echo "CHNK|grid|els_ymlc|head_sha differs"
    exit 3
endif
echo "CHNK|grid|els_ymlc|same head_sha"
exit 0
