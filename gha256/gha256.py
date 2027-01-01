from pathlib import Path
import tempfile,subprocess,os
out=Path("out2").resolve()
for fmt in ("sha1","sha256"):
    with tempfile.TemporaryDirectory(dir=".") as t:
        def git(*args,d=None):
            return subprocess.run(["git",*args],check=True,cwd=t,input=d,stdout=subprocess.PIPE,env=dict(os.environ,
                GIT_AUTHOR_NAME="elihu3tz",GIT_AUTHOR_EMAIL="elihu3tz@users.noreply.github.com",
                GIT_COMMITTER_NAME="elihu3tz",GIT_COMMITTER_EMAIL="elihu3tz@users.noreply.github.com",
                GIT_AUTHOR_DATE="2000-01-01T00:00:00Z",GIT_COMMITTER_DATE="2000-01-01T00:00:00Z")).stdout
        git("init","-q","--bare","--object-format="+fmt)
        b=git("hash-object","-w","--stdin",d=(out/"shell.ymlc").read_bytes()).strip()
        tree=git("mktree",d=b'100644 blob '+b+b'\tshell.ymlc\n').strip()
        head=git("commit-tree",tree,"-m","root=$elihu3tz env=$els").strip()
        data=git("pack-objects","--revs","--stdout",d=head+b"\n")
        (out/("sample.%s.pack"%fmt)).write_bytes(data)
        print("%-7s blob %s\n        tree %s\n        head %s\n        pack %d bytes  %s"
              % (fmt,b.decode(),tree.decode(),head.decode(),len(data),
                 git("index-pack","--strict","--stdin",d=data).decode().strip()))
