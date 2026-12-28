# owner 2026-12-28 22:03, PYAML block made runnable; each change from his text is listed in fixes.chnk
import base64, io, zipfile, hashlib, sys, os
here = os.path.dirname(os.path.abspath(__file__))
b64 = open(os.path.join(here, "blob.b64.txt")).read().replace("\\n", "").strip()
raw = base64.b64decode(b64)
print("CHNK|pyaml|blob|bytes=%d|sha2=%s" % (len(raw), hashlib.sha256(raw).hexdigest()))
with zipfile.ZipFile(io.BytesIO(raw)) as z:
    print("CHNK|pyaml|namespace|http://github.com/elihu3tz.ymlc(els)|comment=%r" % z.comment[:444])
    for f in z.namelist():
        print("CHNK|pyaml|member|%s" % f)
        if f.endswith(("ymlc", ".asdk", ".yml")):
            print(f, z.read(f).decode("utf-8", "replace")[:404])
    if not any(f.endswith(("ymlc", ".asdk", ".yml")) for f in z.namelist()):
        print("CHNK|pyaml|filter|ymlc,.asdk,.yml|members=0")
    z.extractall(os.path.join(here, "out"))
