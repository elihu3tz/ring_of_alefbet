# Python port of the Node.jl frame stack (same order 4->3->2->1, same asserts), xattrs via os.*xattr.
import os, sys
PATH="appsscript.json"; ATTR_ID="user.library-file-id"; ATTR_VERSION="user.library-file-version"
FILE_ID="libfile_fde3_f-f94330a8c7e081919281437a21e2283f_f3fd0279ebb88191b30ae5ac1a5353d2"; VERSION="0"; IDENT=1<<1
manifest=open(sys.argv[1]).read()
def get(k): return os.getxattr(PATH,k).decode()
def f1():
    assert get(ATTR_ID)==FILE_ID; assert get(ATTR_VERSION)==VERSION; return True
def f2(): os.setxattr(PATH,ATTR_ID,FILE_ID.encode()); return True
def f3(): os.setxattr(PATH,ATTR_VERSION,VERSION.encode()); return True
def f4():
    assert os.path.isfile(PATH); assert open(PATH).read().strip()==manifest.strip(); assert get(ATTR_ID)==FILE_ID; return True
frames=(f1,f2,f3,f4)
def R(i=len(frames)):
    if i==0: return dict(ident=IDENT,result=True,exit=0)
    try: ok=frames[i-1]()
    except Exception as e: print(f"CHNK|R|{IDENT}|frame|{i}|F|{type(e).__name__}: {e}"); sys.exit(125)
    print(f"CHNK|R|{IDENT}|frame|{i}|T"); return R(i-1)
print(R())
