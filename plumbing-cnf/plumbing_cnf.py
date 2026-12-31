# DRAFT, reading by Claude: the base85 plumbing text as unit clauses. Bit order = the one join-z3/join.js uses: (byte >> bit) & 1, bit 0 first.
# input: stream/doc/plumbing.zlib.b85 of ring_of_alefbet @elihu3tz, as it stands
import sys,hashlib
b=open(sys.argv[1],'rb').read().strip()
n=len(b)*8
print("c DRAFT, not the owner's own file")
print("c SOURCE=stream/doc/plumbing.zlib.b85 bytes=%d sha256=%s"%(len(b),hashlib.sha256(b).hexdigest()))
print("c variable 8*k+j+1 = bit j of character k; 1 is the positive literal")
print("p cnf %d %d"%(n,n))
for i in range(n): print((i+1) if b[i//8]>>(i%8)&1 else -(i+1),0)
