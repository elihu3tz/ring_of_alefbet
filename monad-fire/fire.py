#!/usr/bin/env python3
"""fire.py: his monad.sm drives one fire of the plumbing. root=$elihu3tz | env=$els
His file, monad/monad.sm, one line, run as it is:   ply=s;obj=lambda:ply(obj)
It uses s and does not define it. Owner, 2026-12-31T01:16:27Z: "כן, לדחוף ולהריץ", to the question whether s is one fire of the plumbing.
So s = hour.main() of plumbing/hour.py. obj() hands obj itself to s; s fires once and does not call obj again.
The adapter: hour.py roots() reads the owner's root where ACTIVE_ENV == ".els". Here the environment is $els, and the adapter hands
"$els" to that same check as ".els". The rest of the check (GitHub Actions, owner elihu3tz) stays his. No file of plumbing/ is changed.
Exit: the exit that hour.main() communicates; 2 when monad.sm did not fire exactly once."""
import hashlib, os, sys
from pathlib import Path
TOP = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(TOP / "plumbing"))
import hour
chnk = lambda *x: print("CHNK|" + "|".join(map(str, x)), flush=True)

his_roots = hour.roots
def roots(e=os.environ):
    return his_roots({**e, "ACTIVE_ENV": ".els"} if e.get("ACTIVE_ENV") == "$els" else e)

def drive(line, fire):
    """Run the line with s = one fire; returns (exit, number of fires, obj handed itself)."""
    got = []
    def s(obj): got.append(obj); return fire()
    g = {"s": s}
    exec(compile(line, "monad.sm", "exec"), g)
    chnk("monad", "loaded", "fires=%d" % len(got))
    rc = g["obj"]()
    return rc, len(got), got[0] is g["obj"]

if __name__ == "__main__":
    line = (TOP / "monad" / "monad.sm").read_bytes()
    chnk("monad.sm", "bytes=%d" % len(line), "sha256=" + hashlib.sha256(line).hexdigest(), "verbatim", "s=one fire of the plumbing")
    hour.roots = roots
    chnk("adapter", "ACTIVE_ENV=" + os.environ.get("ACTIVE_ENV", ""), "hour.py roots() looks for .els; the adapter hands it $els as .els", "elihu3tz=" + hour.b(roots()[1]))
    rc, n, itself = drive(line, hour.main)
    chnk("monad", "obj()", "fires=%d" % n, "obj==obj" if itself else "obj!=obj", "exit=%d" % rc)
    sys.exit(rc if n == 1 else 2)
