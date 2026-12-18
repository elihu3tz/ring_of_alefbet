#!/bin/sh
# chnk_accum.sh: accumulation law for CHNK records.
# Usage: sh chnk_accum.sh < records.chnk
#
# Record (7 fields, split limit 6, so the last field may itself contain |):
#   CHNK|agent|scope|kind|key|tri|value      tri is T, F or U
#
# Accumulation: no record replaces an earlier one. Every record adds to the
# state built up since the first line, and the whole history is kept.
#
# Ternary law, per scope.key:
#   U -> T or F       resolve   (allowed)
#   same -> same      confirm   (allowed)
#   T <-> F           CONFLICT  (a decided state may not be flipped silently)
#   T or F -> U       CONFLICT  (a decided state may not drop back to unknown)
#
# Numeric law, for kind=init and kind=delta (value is an integer):
#   init sets a key's starting weight, once per key
#   delta adds to that key: state_n = state_(n-1) + delta_n
#   CONSERVATION: sum(init) = 100 and sum(delta) = 0, so the total stays 100
#   RESTORE: state - sum(deltas) = init, for every key
#
# Exit 0 when every law holds, 125 when a law breaks, 2 on a bad record.
awk -F'|' '
function isint(s) { return s ~ /^-?[0-9]+$/ }
/^[[:space:]]*(#|$)/ { next }
{
  if ($1 != "CHNK" || NF < 7) { printf "BAD %d: %s\n", NR, $0; bad = 1; next }
  val = $7; for (i = 8; i <= NF; i++) val = val "|" $i      # split limit 6
  agent = $2; scope = $3; kind = $4; key = $5; tri = $6
  if (tri != "T" && tri != "F" && tri != "U") { printf "BAD %d tri=%s\n", NR, tri; bad = 1; next }
  k = scope "." key; n++

  # ternary accumulation
  prev = (k in st) ? st[k] : ""
  if (prev == "" || prev == "U" || prev == tri) {
    if (prev == "U" && tri != "U") printf "RESOLVE %d %s U->%s\n", NR, k, tri
    st[k] = tri
  } else {
    printf "CONFLICT %d %s %s->%s (kept %s)\n", NR, k, prev, tri, prev; fail = 1
  }

  # numeric accumulation
  if (kind == "init" || kind == "delta") {
    if (!isint(val)) { printf "BAD %d value=%s\n", NR, val; bad = 1; next }
    if (kind == "init") {
      if (k in init) { printf "CONFLICT %d %s second init\n", NR, k; fail = 1; next }
      init[k] = val + 0; w[k] = val + 0; si += val
    } else {
      if (!(k in init)) { printf "CONFLICT %d %s delta before init\n", NR, k; fail = 1; next }
      w[k] += val; sd[k] += val; sdt += val
    }
    total = 0; for (j in w) total += w[j]
    printf "STATE %d %s=%d total=%d\n", NR, k, w[k], total
  }
}
END {
  if (bad) exit 2
  if (length(init) > 0) {
    cons = (si == 100 && sdt == 0)
    printf "CONSERVATION init=%d delta=%d %s\n", si, sdt, cons ? "PASS" : "FAIL"
    if (!cons) fail = 1
    for (k in init) if (w[k] - sd[k] != init[k]) { printf "RESTORE FAIL %s\n", k; fail = 1 }
  }
  printf "LAW %s records=%d\n", fail ? "FAIL" : "PASS", n
  exit fail ? 125 : 0
}'
