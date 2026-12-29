# two_sides.py BLOB_FILE PREFIX URI GIVEN128 -- the other side gives suffix.xof as SHAKE128 (32 bytes); this side holds SHAKE256 (64 bytes).
# Owner: "תן לshake256 להכריע על ידי suffix.xof=post.gate אבל כשקילות, כלומר היחס שלהם שווה 1"
# The two hashes of one blob are never equal to each other, so the gate recomputes the other side's one over our blob:
# equal = both sides hold the same bytes, and then the SHAKE256 of those bytes is the result. exit 0 open, 125 closed, 2 missing. root=$elihu3tz env=$els
import hashlib, sys
def msg(prefix, blob, uri): return prefix.encode()+b"\0"+blob+b"\0"+uri.encode()
def main(a):
    if len(a) != 4: return 2
    blob = open(a[0], "rb").read()
    if not blob: return 2
    m = msg(a[1], blob, a[2])
    ok = hashlib.shake_128(m).hexdigest(32) == a[3].strip().lower()
    print("CHNK|suffix.xof|given|shake128|%s" % ("==" if ok else "!="))
    print("CHNK|post.gate|%s|exit=%d" % ("open|shake256="+hashlib.shake_256(m).hexdigest(64) if ok else "closed", 0 if ok else 125))
    return 0 if ok else 125
if __name__ == "__main__": sys.exit(main(sys.argv[1:]))
