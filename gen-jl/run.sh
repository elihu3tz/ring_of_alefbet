#!/bin/bash
# run.sh <chnk_branch.cnf>: gen.js renamed to gen.jl by hand, the text verbatim, and run by julia as it stands. The exit of julia is the answer, not a failure.
set -uo pipefail; export ROOT='$elihu3tz' ENV='$els'
[ "$1" -ef chnk_branch.cnf ] || cp "$1" chnk_branch.cnf
e=0; julia --startup-file=no gen.jl > gen.out 2> gen.err || e=$?
head -20 gen.err
echo "CHNK|gen.jl|$(julia --version)|sha256=$(sha256sum < gen.jl | cut -c1-64)|julia exit=$e|stdout bytes=$(wc -c < gen.out)|err md5=$(md5sum < gen.err | cut -c1-32)|root=$ROOT|env=$ENV"
