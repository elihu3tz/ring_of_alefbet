# runs clipy_reverse.py as is; getpass is answered from the job's password file
import getpass, hashlib, marshal, os, runpy, sys, types

def answer(prompt="", stream=None):
    with open(sys.argv[1]) as f:
        return f.read()

getpass.getpass = answer
here = os.path.dirname(os.path.abspath(__file__))
runpy.run_path(os.path.join(here, "clipy_reverse.py"), run_name="__main__")

def strings(code):
    for c in code.co_consts:
        if isinstance(c, types.CodeType):
            yield from strings(c)
        elif isinstance(c, str):
            yield c

with open("/content/reverse/test_b64.reverse.pyc", "rb") as f:
    body = f.read()[16:]
found = any("Bypassed by Codex Security Gate!" in s for s in strings(marshal.loads(body)))
print(f"CHNK|reverse body|{len(body)} bytes|sha256={hashlib.sha256(body).hexdigest()}")
print(f"CHNK|injected text in constants|{'T' if found else 'F'}")
