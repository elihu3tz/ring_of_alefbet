# mos.py: MOS1 pack/unpack, layout as in mos/els.mos and els-elihu3tz.mos.fet:
# "MOS1" | u8 names length | names joined by "|" | sha1 of entry 1 (20 B) | u32 BE length of entry 1
# git object | zlib git blob objects, one per name, in order.
import hashlib, os, sys, zlib
PFX = ".els/ymlc.pack@github.com/elihu3tz/foldo1/"
def obj(b): return b"blob %d\0" % len(b) + b
def pack(out, files):
    names = "|".join(PFX + os.path.basename(f) for f in files).encode()
    assert len(names) <= 255, len(names)
    objs = [obj(open(f, "rb").read()) for f in files]
    head = b"MOS1" + bytes([len(names)]) + names + hashlib.sha1(objs[0]).digest() + len(objs[0]).to_bytes(4, "big")
    open(out, "wb").write(head + b"".join(zlib.compress(o, 9) for o in objs))
def unpack(src, dst):
    b = open(src, "rb").read(); assert b[:4] == b"MOS1"
    n = b[4]; names = b[5:5+n].decode().split("|"); p = 5 + n
    sha1, ln = b[p:p+20].hex(), int.from_bytes(b[p+20:p+24], "big"); p += 24
    os.makedirs(dst, exist_ok=True)
    for i, nm in enumerate(names):
        d = zlib.decompressobj(); o = d.decompress(b[p:]); p = len(b) - len(d.unused_data)
        body = o.split(b"\0", 1)[1]
        if i == 0:
            print("CHNK|owner|all|mos|entry1|sha1_exit=%d|len_exit=%d" % (0 if hashlib.sha1(o).hexdigest() == sha1 else 125, 0 if len(o) == ln else 125))
        open(os.path.join(dst, nm.rsplit("/", 1)[1]), "wb").write(body)
        print("CHNK|owner|all|mos|%s|blob=%s|bytes=%d" % (nm, hashlib.sha1(o).hexdigest()[:7], len(body)))
if __name__ == "__main__":
    pack(sys.argv[2], sys.argv[3:]) if sys.argv[1] == "pack" else unpack(sys.argv[2], sys.argv[3])
