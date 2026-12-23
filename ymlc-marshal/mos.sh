bash -lc /bin/bash -lc "uv run --no-project python - <<'PY'
from pathlib import Path
import tarfile
p=Path('inputs/mos.binc')
with tarfile.open(p,'r:gz') as t:
 for m in t:
  if m.isfile() and m.name in ('not_in_file.ymlc','node.out','env_state.log','github_state.log','LC.bin'):
   data=t.extractfile(m).read()
   for idx,line in enumerate(data.splitlines(),1):
    if b'marshal.verify' in line.lower():
     print(f'{m.name}:{idx}: {line.decode(\"u8\",errors=\"replace\")[:500]}')
PY"
status=$?; echo "exit $status"
echo "CHNK|status|b15|$(uv run --no-project python -c 'import sys;v=int(sys.argv[1])&255;A="0123456789abcde";print(A[v//225]+A[v//15%15]+A[v%15])' $status)"
echo "CHNK|exit|b85|$(uv run --no-project python -c 'import base64,sys;print(base64.a85encode(bytes([int(sys.argv[1])&255])).decode())' $status)"
