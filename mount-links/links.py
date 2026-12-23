# links.py — owner 18:40: "את הidles תקשר בhardlinks לכל הmos ... וכל קישור עטוף ב.zlib וgitblob"
# owner 18:42: md5 per link (else sha3 with sha1 before it), sha2 per connected pair,
# sha1 over a cycle, then sha256 with the complete mount.
# Usage: links.py <els dir> <idles.rs> <mount file>... -- <mos file>...
import sys; sys.stdout.reconfigure(encoding="utf-8")
import hashlib, os, re, sys, zlib
a = sys.argv[1:]; els, idles_rs = a[0], a[1]; k = a.index("--")
mount, mos = a[2:k], a[k + 1:]
H = lambda n, b: hashlib.new(n, b).hexdigest()
def obj(b): return b"blob %d\0" % len(b) + b
idles = re.findall(r'letter: "([^"]+)", inode: "([0-9A-F]{2})", idle_seconds: (Some\((\d+)\)|None)', open(idles_rs, encoding="utf-8").read())
print("CHNK|owner|all|links|IDLES|%d|MOS|%d" % (len(idles), len(mos)))
wrap = os.path.join(els, "links", "wrap"); os.makedirs(wrap, exist_ok=True)
src = {}
for m in mos:
    b = open(m, "rb").read(); n = os.path.basename(m)
    z = os.path.join(wrap, n + ".zlib"); g = os.path.join(wrap, n + ".gitblob")
    open(z, "wb").write(zlib.compress(b, 9)); open(g, "wb").write(zlib.compress(obj(b), 9))
    src[n] = (m, z, g, H("sha1", obj(b)))
    print("CHNK|owner|all|links|MOS|%s|bytes=%d|blob=%s|md5=%s|zlib_sha256=%s" % (n, len(b), src[n][3], H("md5", b), H("sha256", open(z, "rb").read())))
links = {n: [] for n in src}
for letter, inode, _, secs in idles:
    d = os.path.join(els, "links", "idles", inode + "_" + letter); os.makedirs(d, exist_ok=True)
    for n, (m, z, g, blob) in src.items():
        rows = []
        for s, suf in ((m, ""), (z, ".zlib"), (g, ".gitblob")):
            t = os.path.join(d, n + suf)
            if not os.path.exists(t): os.link(s, t)
            rows.append(0 if os.stat(t).st_ino == os.stat(s).st_ino else 125)
        lb = open(os.path.join(d, n), "rb").read()
        md5_ok = H("md5", lb) == H("md5", open(m, "rb").read())
        line = "CHNK|owner|all|links|LINK|%s|%s|%s|idle=%s|inode_exit=%d,%d,%d|md5_exit=%d" % (inode, letter, n, secs or "U", *rows, 0 if md5_ok else 125)
        if not md5_ok:
            s1 = H("sha1", lb); s3 = H("sha3_256", s1.encode() + lb)
            line += "|sha1=%s|sha3_256=%s|md5_on_break=F" % (s1, s3)
        gz = zlib.decompress(open(os.path.join(d, n + ".gitblob"), "rb").read())
        line += "|gitblob_sha1_exit=%d" % (0 if H("sha1", gz) == blob else 125)
        print(line); links[n].append((inode, letter, lb, md5_ok))
for n, L in links.items():
    pairs = [(L[i], L[(i + 1) % len(L)]) for i in range(len(L))]
    ok = 0
    for (i1, l1, b1, _), (i2, l2, b2, _) in pairs:
        e = 0 if H("sha256", b1) == H("sha256", b2) else 125; ok += e == 0
        print("CHNK|owner|all|links|PAIR|%s|%s_%s--%s_%s|sha256_exit=%d" % (n, i1, l1, i2, l2, e))
    if ok == len(pairs):
        c1 = hashlib.sha1(b"".join(H("sha1", obj(b)).encode() for _, _, b, _ in L)).hexdigest()
        h = hashlib.sha256(c1.encode())
        for f in mount: h.update(open(f, "rb").read())
        print("CHNK|owner|all|links|CYCLE|%s|links=%d|sha1=%s|sha256_with_mount=%s" % (n, len(L), c1, h.hexdigest()))
    else:
        print("CHNK|owner|all|links|CYCLE|%s|closed=F" % n)
