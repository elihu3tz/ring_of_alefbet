#!/bin/bash
# build_pyc.sh: .py -> .pyc (py_compile, checked hash) and arcs.sh -> arcs.shc (shc), into pyc/ beside this file.
# Needs shc and a C compiler. The .pyc run only on the Python version that built them.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"
mkdir -p pyc
"${PYTHON:-python3}" -I - arc_rest.py fuse_jax.py fuse_machine_tpu.py ../sch-k3/in/sch_k3.py <<'IN'
import os, py_compile, sys
for src in sys.argv[1:]:
    name = os.path.basename(src)
    out = "pyc/" + name + "c"
    py_compile.compile(src, cfile=out, dfile=name, doraise=True,
                       invalidation_mode=py_compile.PycInvalidationMode.CHECKED_HASH)
    print("CHNK|build|" + out + "|" + sys.implementation.cache_tag)
IN
shc -r -f arcs.sh -o pyc/arcs.shc
rm -f arcs.sh.x.c
echo "CHNK|build|pyc/arcs.shc|shc"
