#!/bin/bash
# chnk-handshake check in reglang: only what a regular language can decide.
# HEAD and every LINE match check.reg; SPECTRAL = the body matches .{300,} (grep -z: one string).
# Equal byte counts (said == got) and the accumulation law are not regular: U, not run.
export LC_ALL=C
here=$(cd -- "$(dirname -- "$0")" && pwd)
re() { awk -F'\t' -v k="$1" '$1==k{print $2}' "$here/check.reg"; }
IFS= read -r head
body=$(mktemp); trap 'rm -f "$body"' EXIT; cat > "$body"
[[ $head =~ $(re HEAD) ]] && h=T || h=F
grep -qvE "$(re LINE)" "$body" && l=F || l=T
grep -qzE "$(re SPECTRAL)" "$body" && sp=T || sp=F
echo "REG chnk/1 HEAD=$h LINES=$l SPECTRAL=$sp BYTES=U LAW=U"
