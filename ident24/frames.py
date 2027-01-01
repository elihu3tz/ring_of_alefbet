#!/usr/bin/env python3
"""frames.py <diffs> <out dir>: the diffs in two frames, ident=2 a field in both.
diffs.cghc  C marshal: "C shell printf, לא Python marshal. ident=8 שדה, לא indent." (owner, 2026-12-27), the form of his printf frame, here with ident=2
diffs.pyc   CPython marshal: py_compile with a checked hash, as idles-fuses/build_pyc.sh does; its bytes belong to the Python version that built it"""
import os, py_compile, sys
text, out = open(sys.argv[1], encoding="utf-8").read(), sys.argv[2]
if any(c in text for c in "'\\!"): sys.exit("CHNK|diffs|a character the printf frame cannot carry verbatim|exit=2")
open(out + "/diffs.cghc", "w", encoding="utf-8").write("""#!/bin/tcsh -f
# root: $elihu3tz
# frame: C shell printf (marshal). ident: 2 (field). u8: 8 bits
set frame = "CHNK"
set frame_u8 = ( 67 72 78 75 )
set root = '$elihu3tz'
set ident = 2
setenv payload '%s'
bash -l -c 'printf "%%s" "$payload"'
""" % text.replace("\n", "\\\n"))
src = out + "/diffs.py"
open(src, "w", encoding="utf-8").write('frame = "CHNK"\nroot = "$elihu3tz"\nident = 2\npayload = %r\nif __name__ == "__main__":\n    import sys\n    sys.stdout.buffer.write(payload.encode("utf-8"))\n' % text)
py_compile.compile(src, cfile=out + "/diffs.pyc", dfile="diffs.py", doraise=True, optimize=0, invalidation_mode=py_compile.PycInvalidationMode.CHECKED_HASH)
os.remove(src)
