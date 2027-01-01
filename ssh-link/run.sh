#!/bin/bash
# run.sh <repo dir> <bare git dir>: each named blob is found by its name and id in the git tree, without its content; then the circle closes.
set -euo pipefail
r=$1; export GIT_DIR=$2 GIT_NO_LAZY_FETCH=1; k=$r/ssh-link/links
has() { [ "$(git rev-parse "$1:$2")" = "$3" ]; o=content; git cat-file -e "$3" 2>/dev/null || o='NOT(opened)'; echo "CHNK|tree|$2|$3|==|$o"; [ "$o" = 'NOT(opened)' ]; }
has refs/links/els_status mount-els-status/els_status.json "$(grep -oP 'link\|fetch\|blob=\K[0-9a-f]{40}' $k)"
has "$(grep -oP 'ref=\K[0-9a-f]{40}' $k)" els-model/C.marshal "$(grep -oP 'C\.marshal.*blob=\K[0-9a-f]{40}' $k)"
for f in cghc pyc; do grep -q "dumps/ident24.$f|ident=2|sha256=$(sha256sum < "$r/dumps/ident24.$f" | cut -c1-64)$" $k; echo "CHNK|sha256|dumps/ident24.$f|=="; done
n=$(cat "$r"/ssh-link/* "$r"/dumps/ident24.* | grep -aciE 'PRIVATE KE[Y]|ssh-(rsa|ed25519|dss) AAA[A]|SHA256:[A-Za-z0-9+/]{43}' || true); echo "CHNK|keys|in the circle|count=$n"; [ "$n" = 0 ]
bash "$r/ssh-link/close.sh" $k "$r/ssh-link/close"
sed '1s/NOT(active)/active/' $k > w; rc=0; bash "$r/ssh-link/close.sh" w "$r/ssh-link/close" | tail -1 || rc=$?
echo "CHNK|circle|one link changed to active|exit=$rc|expected=125"; [ $rc = 125 ]
