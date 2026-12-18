#!/usr/bin/env python3
"""unzigo.py: unpack a ZIGO/1 container, checking each member's CRC32 and SHA256.
Entry: b'b' | u16 name length | name | u32 size | u32 crc32 | 32-byte sha256 | body (big-endian).
Usage: python3 -I unzigo.py FILE.zigo OUTDIR   (prints one CHNK line per member)"""
import hashlib, pathlib, struct, sys, zlib

src, out = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
d = src.read_bytes()
if d[:5] != b"ZIGO\x01":
    sys.exit("CHNK|els|unzigo|header|%s|F|not ZIGO/1" % src)
count, p, bad = d[7], 8, 0
for _ in range(count):
    if d[p:p + 1] != b"b":
        sys.exit("CHNK|els|unzigo|entry|%d|F|bad tag" % p)
    n = struct.unpack(">H", d[p + 1:p + 3])[0]
    name = d[p + 3:p + 3 + n].decode()
    q = p + 3 + n
    size, crc = struct.unpack(">II", d[q:q + 8])
    sha, body = d[q + 8:q + 40], d[q + 40:q + 40 + size]
    ok = len(body) == size and zlib.crc32(body) == crc and hashlib.sha256(body).digest() == sha
    bad += not ok
    target = (out / name).resolve()
    if out.resolve() not in target.parents:
        sys.exit("CHNK|els|unzigo|path|%s|F|outside OUTDIR" % name)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(body)
    print("CHNK|els|unzigo|member|%s|%s|bytes=%d sha256=%s" % (name, "T" if ok else "F", size, sha.hex()))
    p = q + 40 + size
print("CHNK|els|unzigo|container|%s|%s|members=%d trailer=%d" % (src.name, "F" if bad else "T", count, len(d) - p))
sys.exit(1 if bad else 0)
