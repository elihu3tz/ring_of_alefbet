# hashes.py: the hash order of the owner's words (quoted in plumb.sh), on the host. Prints CHNK lines.
# link <i> <mos>: git blob sha1 + md5 of one mos.  close <mos1> <mos2> <mos3>: pairs, cycle, close.
# mos3.wrap = the three mos one after the other in git tree order; cycle and close as in mount-links/links.py.
import hashlib, os, sys
sys.stdout.reconfigure(encoding="utf-8", newline="\n")
H = lambda n, b: hashlib.new(n, b).hexdigest()
blob = lambda b: H("sha1", b"blob %d\0" % len(b) + b)
if sys.argv[1] == "link":
    n = os.path.basename(sys.argv[3]); b = open(sys.argv[3], "rb").read()
    print("CHNK|plumbing|action=%s|%s|bytes=%d|blob=%s|md5=%s" % (sys.argv[2], n, len(b), blob(b), H("md5", b)))
else:
    N = [os.path.basename(p) for p in sys.argv[2:5]]; B = [open(p, "rb").read() for p in sys.argv[2:5]]
    for i in range(3):
        j = (i + 1) % 3
        print("CHNK|plumbing|pair|%s--%s|sha256_exit=%d" % (N[i], N[j], 0 if H("sha256", B[i]) == H("sha256", B[j]) else 125))
    w = b"".join(B); c = H("sha1", b"".join(blob(b).encode() for b in B))
    print("CHNK|plumbing|wrap|mos3.wrap|bytes=%d|blob=%s" % (len(w), blob(w)))
    print("CHNK|plumbing|cycle|sha1=%s" % c)
    print("CHNK|plumbing|close|sha256=%s" % H("sha256", c.encode() + w))
