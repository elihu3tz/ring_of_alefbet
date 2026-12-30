#!/bin/bash
# pyc.sh <in.ghc> <out.ghc>: a .pyc run on the .ghc. Each .cghc member is run (tcsh), and what it prints goes into a .pyc beside it, in the form of
# dumps/ident24.pyc (ident24/frames.py: py_compile, checked hash). out.ghc = the members of in.ghc and the .pyc, as chunkic.ghc holds chunkic.pyc beside
# chunkic.shc. Each .pyc is then run out of out.ghc, and sha256 is read against the .cghc and the .shc. in.ghc is read only. exit 0 every line ==, 125 one is !=.
# Owner, 2026-12-30T23:34:40Z: "נסה להריץ pyc על הghc"
set -uo pipefail; export LC_ALL=C.UTF-8; rc=0; T=$(mktemp -d); mkdir "$T/a" "$T/b"; s() { sha256sum < "$1" | cut -c1-64; }
q() { [ "$2" = "$3" ] && e='==' || { e='!='; rc=125; }; echo "CHNK|ghc-pyc|$1|$2 $e $3"; }
echo "CHNK|ghc-pyc|in|$(basename "$1")|bytes=$(wc -c < "$1")|members=$(tar tf "$1" | wc -l)|sha256=$(s "$1")"; tar -C "$T/a" -xf "$1"
P=$(python3 -I -c 'import sys; print(sys.implementation.cache_tag)')
for c in "$T"/a/*.cghc; do n=$(basename "$c" .cghc)
  tcsh -f "$c" > "$T/$n.c"; e=$?; echo "CHNK|ghc-pyc|$n.cghc|tcsh|exit=$e|lines=$(wc -l < "$T/$n.c")"
  python3 -I - "$T/$n.c" "$T/a/$n.pyc" "$n" <<'PY'
import os, py_compile, sys, tempfile
text, out, n = open(sys.argv[1], encoding="utf-8").read(), sys.argv[2], sys.argv[3]
d = tempfile.mkdtemp(); src = os.path.join(d, n + ".py")
open(src, "w", encoding="utf-8").write('frame = "CHNK"\nroot = "$elihu3tz"\nident = 8\npayload = %r\nif __name__ == "__main__":\n    import sys\n    sys.stdout.buffer.write(payload.encode("utf-8"))\n' % text)
py_compile.compile(src, cfile=out, dfile=n + ".py", doraise=True, optimize=0, invalidation_mode=py_compile.PycInvalidationMode.CHECKED_HASH)
PY
  echo "CHNK|ghc-pyc|$n.pyc|py_compile|exit=$?|$P|bytes=$(wc -c < "$T/a/$n.pyc")|magic=$(head -c 4 "$T/a/$n.pyc" | od -An -tx1 | tr -d ' \n')"
done
(cd "$T/a" && tar --format=ustar --owner=root:0 --group=root:0 --numeric-owner --mtime=@0 --sort=name -cf "$2" *)
echo "CHNK|ghc-pyc|out|$(basename "$2")|bytes=$(wc -c < "$2")|members=$(tar tf "$2" | wc -l)|md5=$(md5sum < "$2" | cut -c1-32)|sha1=$(sha1sum < "$2" | cut -c1-40)|sha256=$(s "$2")"
tar -C "$T/b" -xf "$2"
for c in "$T"/b/*.cghc; do n=$(basename "$c" .cghc)
  python3 -I "$T/b/$n.pyc" > "$T/$n.p"; e=$?; echo "CHNK|ghc-pyc|$n.pyc|out of $(basename "$2")|exit=$e"
  q "$n|.pyc, .cghc" "$(s "$T/$n.p")" "$(s "$T/$n.c")"
  if [ -x "$T/b/$n.shc" ]; then "$T/b/$n.shc" > "$T/$n.g"; q "$n|.pyc, .shc" "$(s "$T/$n.p")" "$(s "$T/$n.g")"; fi
  if [ -n "${3:-}" ] && [ -f "$3/$n" ]; then q "$n|.pyc, $(basename "$(cat "$3/$n")")" "$(s "$T/$n.p")" "$(s "$(cat "$3/$n")")"; fi
done
for m in $(tar tf "$1"); do q "in member $m, out member $m" "$(s "$T/a/$m")" "$(s "$T/b/$m")"; done
echo "CHNK|ghc-pyc|root=$ROOT|env=\$els|exit=$rc"; exit $rc
