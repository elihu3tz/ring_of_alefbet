"""hf-cli inside a .clipy: clipy_v1_signature + the marshal code object of a small launcher.
hf_clipy.py pack <out.clipy>          write it (plain body, no password)
hf_clipy.py run <in.clipy> [hf args]  read it back and run hf from its code object
The launcher carries no package and no token: huggingface_hub has to be installed beside it. marshal is tied to
the Python version, so pack and run use the same python."""
import hashlib, marshal, sys, types
SIG = b"clipy_v1_signature:"                  # as in clipy-reverse/clipy_reverse.py
LAUNCHER = '''# hf-cli
import sys
from huggingface_hub.cli.hf import main
sys.argv[0] = "hf"
main()
'''

def pack(path):
    body = marshal.dumps(compile(LAUNCHER, "<hf.clipy>", "exec"))
    with open(path, "wb") as f: f.write(SIG + body)
    print("CHNK|clipy|pack|%d bytes|md5=%s|sha2=%s" % (len(body), hashlib.md5(body).hexdigest(), hashlib.sha256(body).hexdigest()))

def run(path, args):
    with open(path, "rb") as f: data = f.read()
    if not data.startswith(SIG): sys.exit("signature not found")
    code = marshal.loads(data[len(SIG):])
    if not isinstance(code, types.CodeType): sys.exit("not a code object")
    sys.argv = [path] + args
    exec(code, {"__name__": "__main__"})

if len(sys.argv) > 2 and sys.argv[1] == "pack": pack(sys.argv[2])
elif len(sys.argv) > 2 and sys.argv[1] == "run": run(sys.argv[2], sys.argv[3:])
else: sys.exit(__doc__)
