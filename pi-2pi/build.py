# build.py <source.py> <out.pyc>: the source as pyc, Python 3.12, hash-based and unchecked, so the same source gives the same bytes
import py_compile, sys
py_compile.compile(sys.argv[1], sys.argv[2], dfile="pi_2pi.py", doraise=True, optimize=0, invalidation_mode=py_compile.PycInvalidationMode.UNCHECKED_HASH)
