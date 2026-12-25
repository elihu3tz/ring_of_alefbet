import hashlib
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch
from roa_fix import execute_lean, link_local

class LeanDispatchTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root=Path(self.tmp.name)
        self.repo=self.root/"ring.git"
        subprocess.run(["git","init","--bare",str(self.repo)],check=True,capture_output=True)
        self.g("config","user.name","Synthetic test")
        self.g("config","user.email","test@example.invalid")
        self.source=b"example : True := trivial\n"
        self.exe=self.root/"mock-lean"
        self.exe.write_text("runtime mock marker")
    def g(self,*args,data=None):
        p=subprocess.run(["git","--git-dir",str(self.repo),*args],input=data,capture_output=True,check=True)
        return p.stdout.decode().strip()
    def blob(self,value):
        return self.g("hash-object","-w","--stdin",data=value)
    def tree(self,rows):
        return self.g("mktree",data=("".join(f"{mode} {typ} {oid}\t{name}\n" for mode,typ,oid,name in rows)).encode())
    def fixture(self, bad_digest=False, close=True):
        src=self.blob(self.source)
        lane=self.tree([("100644","blob",src,"Certificate.lean")])
        manifest={"run_id":123,"conclusion":"success","artifacts":[{"name":"lean-4-forward","hash_verified":True,"files":[{"name":"Certificate.lean","size":len(self.source),"sha256":("0"*64 if bad_digest else hashlib.sha256(self.source).hexdigest())}]}]}
        m=json.dumps(manifest).encode();mid=self.blob(m)
        index={"schema":"roa-publication-index/v1","manifests":[{"run":123,"path":"publication-manifest.json","sha256":hashlib.sha256(m).hexdigest(),"blob":mid}]}
        ib=self.blob(json.dumps(index).encode())
        t=self.tree([("100644","blob",ib,"index.json"),("100644","blob",mid,"publication-manifest.json"),("040000","tree",lane,"lean-4-forward")])
        c=self.g("commit-tree",t,data=b"synthetic publication\n")
        if close: self.assertEqual(link_local(self.repo,c,"index.json",ib)["NAND"],"T")
        return c,ib
    def invoke(self, c, ib, version="4.33.1", exit_code=0):
        original=subprocess.run
        calls=[]
        def fake(args,**kwargs):
            if args[0] != str(self.exe): return original(args,**kwargs)
            calls.append(args)
            if args[1]=="--version": return subprocess.CompletedProcess(args,0,f"Lean (version {version})".encode(),b"")
            self.assertEqual(Path(args[1]).read_bytes(),self.source)
            return subprocess.CompletedProcess(args,exit_code,b"test output",b"")
        with patch("roa_fix.subprocess.run",side_effect=fake):
            v=execute_lean(self.repo,c,"index.json",ib,"123","lean-4-forward",self.exe,10)
        return v,calls
    def test_gate_open_no_runtime(self):
        c,ib=self.fixture(close=False);v,calls=self.invoke(c,ib)
        self.assertEqual((v["NAND"],v["execution"],calls),("F","U",[]))
    def test_correct_dispatch(self):
        c,ib=self.fixture();v,calls=self.invoke(c,ib)
        self.assertEqual((v["NAND"],v["execution"],v["state"],len(calls)),("T","T","FIX · R executed",2))
        digest=v.pop("receipt_sha256")
        self.assertEqual(digest,hashlib.sha256(json.dumps(v,sort_keys=True,separators=(",",":"),ensure_ascii=False).encode()).hexdigest())
    def test_wrong_version_no_execution(self):
        c,ib=self.fixture();v,calls=self.invoke(c,ib,version="4.0.0")
        self.assertEqual((v["execution"],len(calls)),("U",1))
    def test_hash_mismatch_no_runtime(self):
        c,ib=self.fixture(bad_digest=True);v,calls=self.invoke(c,ib)
        self.assertEqual((v["execution"],calls),("U",[]))
    def test_lean_nonzero(self):
        c,ib=self.fixture();v,calls=self.invoke(c,ib,exit_code=1)
        self.assertEqual((v["NAND"],v["execution"],v["mathematical_proof"]),("T","F","U"))

if __name__=="__main__":
    unittest.main()
