#!/usr/bin/env python3
"""post.gate: opens when two suffixes are equal (ratio 1). Read-only, hashes only, prints no content.
Owner: "תן לshake256 להכריע על ידי suffix.xof=post.gate אבל כשקילות, כלומר היחס שלהם שווה 1"
suffix = SHAKE128 (32 bytes) and SHAKE256 (64 bytes) over prefix \\0 blob \\0 uri, as in the owner's script.
Agents' reading: blob = the raw bytes of the output; the same prefix and uri on both sides.
  post_gate.py PREFIX URI FILE         print the suffix of FILE
  post_gate.py PREFIX URI FILE FILE2   compare; exit 0 open, 125 closed, 2 missing or empty input"""
import hashlib, sys

def suffix(prefix, uri, path):
    with open(path, "rb") as f: blob = f.read()
    if not blob: raise OSError("empty input")
    m = prefix.encode() + b"\0" + blob + b"\0" + uri.encode()
    return hashlib.shake_128(m).hexdigest(32), hashlib.shake_256(m).hexdigest(64)

def main(a):
    if len(a) not in (3, 4): print(__doc__, file=sys.stderr); return 2
    try: s = [suffix(a[0], a[1], p) for p in a[2:]]
    except OSError as e: print("CHNK|post.gate|exit=2|" + (e.strerror or str(e))); return 2
    for x in s: print("CHNK|suffix.xof|%s|%s" % x)
    if len(s) == 1: return 0
    ok = s[0] == s[1]
    print("CHNK|post.gate|%s|exit=%d" % ("==" if ok else "!=", 0 if ok else 125))
    return 0 if ok else 125

sys.exit(main(sys.argv[1:]))
