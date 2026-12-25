import json
import pathlib
import subprocess
import sys
import tempfile
import unittest

SCRIPT = pathlib.Path(__file__).with_name("roa_fix.py").resolve()

def cmd(*args, data=None):
    return subprocess.run(args, input=data, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                          check=True).stdout.strip().decode()

class GateTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.repo = pathlib.Path(self.tmp.name) / "ring.git"
        cmd("git", "init", "--bare", str(self.repo))
        self.g("config","user.name","ROA synthetic test")
        self.g("config","user.email","test@example.invalid")
        self.blob = self.g("hash-object","-w","--stdin",data=b'{"evidence":"synthetic"}\n')
        tree = self.g("mktree",data=f"100644 blob {self.blob}\treceipt.json\n".encode())
        self.commit = self.g("commit-tree",tree,data=b"synthetic receipt\n")

    def g(self,*args,data=None):
        return cmd("git","--git-dir",str(self.repo),*args,data=data)

    def call(self, op="verify", blob=None, path="receipt.json", commit=None):
        a=[sys.executable,str(SCRIPT),op,"--bare",str(self.repo),"--commit",commit or self.commit,"--path",path]
        if blob: a += ["--blob",blob]
        p=subprocess.run(a,capture_output=True,text=True)
        return p.returncode,json.loads(p.stdout)

    def test_closed_and_idempotent(self):
        self.assertEqual(self.call()[1]["NAND"],"F")
        code,v=self.call("link-local",self.blob)
        self.assertEqual((code,v["NAND"],v["pack_verified"]),(0,"T","T"))
        note=v["note_blob"]
        self.assertEqual(self.call("link-local",self.blob)[1]["note_blob"],note)
        self.assertEqual(self.call()[1]["state"],"FIX · Closed")

    def test_wrong_blob(self):
        other=self.g("hash-object","-w","--stdin",data=b"other")
        code,v=self.call(blob=other)
        self.assertEqual((code,v["blob_exists"],v["link_valid"]),(1,"T","F"))

    def test_missing_blob(self):
        code,v=self.call(blob="0"*40)
        self.assertEqual((code,v["blob_exists"],v["NAND"]),(1,"F","F"))

    def test_missing_commit(self):
        code,v=self.call(commit="0"*40)
        self.assertEqual((code,v["commit_exists"],v["NAND"]),(1,"F","F"))

    def test_wrong_note_refuses_overwrite(self):
        self.g("notes","--ref=refs/notes/roa-fix","add","-m","unrelated",self.commit)
        before=self.g("notes","--ref=refs/notes/roa-fix","list",self.commit)
        self.assertEqual(self.call()[1]["note_link_valid"],"F")
        self.assertEqual(self.call("link-local")[1]["NAND"],"U")
        self.assertEqual(self.g("notes","--ref=refs/notes/roa-fix","list",self.commit),before)

    def test_missing_path(self):
        self.assertEqual(self.call(path="no.json")[1]["NAND"],"F")

    def test_loose_blob_not_closed(self):
        from roa_fix import record
        note=record(self.repo,self.commit,"receipt.json",self.blob)
        self.g("notes","--ref=refs/notes/roa-fix","add","-m",json.dumps(note),self.commit)
        _,v=self.call()
        self.assertEqual((v["note_link_valid"],v["pack_verified"],v["NAND"]),("T","F","F"))

if __name__=="__main__":
    unittest.main()
