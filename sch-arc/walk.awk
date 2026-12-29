# walk.awk: walks the arcs in the order of the map with a stack of inodes. An arc that lands on an inode still on the stack closes.
$1 == "@INODE" { split($2, a, "="); ino[a[2]] = 1; if (first == "") first = a[2]; next }
$1 == "@ARC" { m++; for (i = 2; i <= NF; i++) { split($i, a, "="); v[m, a[1]] = a[2] }
  if (!(v[m,"from"] in ino) || !(v[m,"to"] in ino) || v[m,"n"] !~ /^[1-9][0-9]*$/) bad = 1; next }
END {
  if (bad || !m) { print "CHNK|arc|map|exit=2"; exit 2 }
  u = first; on[u] = 1; seq = u
  for (k = 1; k <= m; k++) {
    if (v[k,"from"] != u) { print "CHNK|arc|" v[k,"id"] "|starts at " v[k,"from"] "|walk is at " u "|exit=2"; exit 2 }
    u = v[k,"to"]; n += v[k,"n"]; seq = seq ">" u
    print "CHNK|arc|" v[k,"id"] "|" v[k,"from"] "->" v[k,"to"] "|n=" v[k,"n"] "|form=" v[k,"n"] "pi|walked=" n "pi"
    if (u in on) { print "CHNK|close|" seq "|form=" n "pi|" (u == first ? "at the start" : "inside"); closed = (u == first) }
    on[u] = 1
  }
  if (!closed) { print "CHNK|open|" seq "|form=" n "pi"; exit 125 }
}
