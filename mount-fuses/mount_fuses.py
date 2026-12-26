"""mount_fuses.py: the 63 fuses mounted on .els by hardlink, one path per fuse, from the blobs of ymlc.pack.
Rows: code/rows.py (56 pinned + 7 new), unchanged. Lines: fuse-schema/fuses.chnk, printed as they stand, the mount next to them.
Usage: mount_fuses.py <els dir> <fuses.chnk> <list out>. Runs in the ymlc.pack shell. Exit 0, or 125 when a mount does not match."""
import hashlib, os, sys
sys.path.insert(0, "code"); sys.stdout.reconfigure(encoding="utf-8")
from rows import ROWS
els, lines, out = sys.argv[1:4]
own = {(f[4], f[6]): "|".join(f) for f in (l.rstrip("\n").split("|") for l in open(lines, encoding="utf-8")) if len(f) == 7}
H = lambda n, b: hashlib.new(n, b).hexdigest()
bad, first = 0, {}
for r in ROWS:
    src, dst = os.path.join("blobs", r["blob"]), os.path.join(els, "mount", "fuses", r["path"])
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    os.link(src, dst)
    a, b = open(src, "rb").read(), open(dst, "rb").read()
    inode = 0 if os.stat(src).st_ino == os.stat(dst).st_ino else 125
    md5 = 0 if H("md5", a) == H("md5", b) else 125
    blob = 0 if H("sha1", b"blob %d\0" % len(b) + b) == r["blob"] else 125
    bad += bool(inode or md5 or blob)
    line = own.get((r["path"], r["blob"])) or "CHNK|mos-fet|fuse|%s|%s|%s" % (r["station"], r["path"], r["blob"])
    print("%s|mount:inode_exit=%d|md5_exit=%d|gitblob_exit=%d" % (line, inode, md5, blob))
    first.setdefault(r["blob"], dst)
open(out, "w", encoding="utf-8").write("\n".join(first.values()) + "\n")
print("CHNK|mount|fuses=%d|owner_lines=%d|blobs=%d|exit=%d" % (len(ROWS), len(own), len(first), 125 if bad else 0))
sys.exit(125 if bad else 0)
