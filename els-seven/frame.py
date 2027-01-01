#!/usr/bin/env python3
"""frame.py <in> <out.cghc>: one text in C marshal, the form of dumps/ident24.cghc (ident24/frames.py), here with ident=8.
Owner, 2026-12-27: "C shell printf, לא Python marshal. ident=8 שדה, לא indent."; 2026-12-30T22:45:31Z: "הרץ על c marshal וייצא ghc"."""
import sys
text = open(sys.argv[1], encoding="utf-8").read()
if any(c in text for c in "\\!"): sys.exit("CHNK|marshal|a character the printf frame cannot carry verbatim|exit=2")
open(sys.argv[2], "w", encoding="utf-8").write("""#!/bin/tcsh -f
# root: $elihu3tz
# frame: C shell printf (marshal). ident: 8 (field). u8: 8 bits
set frame = "CHNK"
set frame_u8 = ( 67 72 78 75 )
set root = '$elihu3tz'
set ident = 8
setenv payload '%s'
bash -l -c 'printf "%%s" "$payload"'
""" % text.replace("'", "'\\''").replace("\n", "\\\n"))
