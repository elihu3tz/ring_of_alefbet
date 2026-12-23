uv run python - <<'PY'
from pathlib import Path
import tarfile
p=Path('inputs/mos.binc')
with tarfile.open(p,'r:gz') as t:
 for m in t:
  if m.isfile() and m.name in ('not_in_file.ymlc','node.out','env_state.log','github_state.log','LC.bin'):
   data=t.extractfile(m).read()
   for idx,line in enumerate(data.splitlines(),1):
    if b'marshal.verify' in line.lower():
     print(f'{m.name}:{idx}: {line.decode("u8",errors="replace")[:500]}')
PY
