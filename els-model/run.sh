#!/bin/bash
# run.sh: builds els.cpp and els.zig in a temporary folder, writes the marshal, py/pyc and yml/ymlc files here, compares, keeps the output in els.chnk. ZIG = the zig 0.14.1 command.
set -euo pipefail
cd "$(dirname "$0")"; t=$(mktemp -d); ZIG=${ZIG:-zig}
g++ -std=c++17 -O2 -Wall -Wextra -ffp-contract=off els.cpp -o "$t/els"
$ZIG build-exe els.zig -O ReleaseSafe -femit-bin="$t/els_zig" --cache-dir "$t/cache" --global-cache-dir "$t/global"
"$t/els" write . | tee els.chnk
python3 els.py make .
python3 els.py compare . "$t/els" "$t/els_zig" | tee -a els.chnk
