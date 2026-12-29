# ways.py -- the two ways when sha2 is != : A = one more gitblob (the original by its sha1, compared in sha3, then sha256), B = sha256 at once
import hashlib as H,pathlib,subprocess as S,tempfile
def s2(*b): return H.sha256(b"".join(b)).hexdigest()
def A(d):
    k=(d/"gitkeep").read_bytes(); r=dict(l.split("=") for l in k.decode().splitlines())
    p=S.run(["git","-C",str(d/"s"),"cat-file","blob",r["gitnote_sha1"]],capture_output=True)
    return s2(p.stdout,k) if p.returncode==0 and H.sha3_256(p.stdout).hexdigest()==r["gitnote_sha3"] else None
def B(d): return s2((d/"gitnote").read_bytes(),(d/"gitkeep").read_bytes())
def status(f,d,want): return 0 if f(d)==want else 125
def make(n):
    d=pathlib.Path(tempfile.mkdtemp()); S.run(["git","init","-q","--bare",str(d/"s")],check=True); (d/"gitnote").write_bytes(n)
    o=S.run(["git","-C",str(d/"s"),"hash-object","-w",str(d/"gitnote")],capture_output=True,text=True,check=True).stdout.strip()
    k=f"gitnote_sha1={o}\ngitnote_sha3={H.sha3_256(n).hexdigest()}\n".encode(); (d/"gitkeep").write_bytes(k); return d,o,s2(n,k)
def change(d,o,n,gone=False):
    (d/"gitnote").write_bytes(b"x"+n[1:])
    if gone: (d/"s/objects"/o[:2]/o[2:]).unlink()
