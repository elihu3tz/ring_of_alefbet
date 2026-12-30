#!/usr/bin/env python3
"""namespace elihu3tz <-> claude container, as mos.fet.mos.
Elihu, 2026-12-30 13:30: "חבר בין הnamespace לקונטיינר קלוד בmos.fet.mos"
  shape   as his els-union.yml: LEFT mos fet mos RIGHT, .els/{mos,fet,padding,paddling}, .els/fet/mos.fet.mos = LEFT, fet, RIGHT
  LEFT    snippets of .ymlc on @elihu3tz, verbatim      RIGHT   snippets of the container and of ymlc.sh, verbatim
  MOS1    mos.py of mount-clock, unchanged
usage: connect.py <dir that holds ymlc.pack and ymlc.pack.head>     exit 0 every check ==, 125 a check !=, 2 not read"""
import contextlib, hashlib, io, os, shutil, subprocess, sys, tempfile
sys.dont_write_bytecode = True
from pathlib import Path
H = Path(__file__).resolve().parent; sys.path.insert(0, str(H)); import mos
mos.PFX = ".els/ymlc.pack@github.com/elihu3tz.ymlc/"
URL, BR = "https://github.com/elihu3tz/ring_of_alefbet", "@elihu3tz"
L, R, F = "namespace", "claude", "namespace-claude.mos.fet"
M = [f"{L}.snippets", "fet.cells", f"{R}.snippets"]
SNIP = {M[0]: ["CHNK|reg|ROOT|@elihu3tz|T", "CHNK|reg|ENV|.els|T", "CHNK|ctx|namespace|elihu3tz", "CHNK|link|namespace|elihu3tz/*|T"],
        M[1]: [f"fet|{L}|{R}|curl {BR}:.ymlc", f"fet|{R}|{L}|bash ymlc.sh"],
        M[2]: ["ID=ubuntu", 'VERSION_ID="24.04"', 'bash --noprofile --norc -eo pipefail "$script"; rc=$?']}
bad = 0
def say(tag, ok, more):
    global bad; bad += not ok; print(f"CHNK|{tag}|{'==' if ok else '!='}|{more}")
def run(*a, **k): return subprocess.run(a, capture_output=True, text=True, timeout=120, **k)
head = run("git", "ls-remote", URL, "refs/heads/" + BR).stdout.split("\t")[0]
ymlc = run("curl", "-fsS", f"https://raw.githubusercontent.com/elihu3tz/ring_of_alefbet/{head}/.ymlc").stdout
if not head or not ymlc: print("CHNK|connect|namespace|not read|exit=2"); sys.exit(2)
src = {M[0]: ymlc.splitlines(), M[2]: Path("/etc/os-release").read_text().splitlines() + (H / "ymlc.sh").read_text().splitlines()}
for n in (M[0], M[2]):
    for s in SNIP[n]: say(f"verbatim|{n}", s in src[n], s)
E = H / ".els"; shutil.rmtree(E, ignore_errors=True)
for d in ("mos", "fet", "padding", "paddling"): (E / d).mkdir(parents=True)
with tempfile.TemporaryDirectory() as t, contextlib.redirect_stdout(io.StringIO()):
    for n, s in SNIP.items(): Path(t, n).write_text("\n".join(s) + "\n")
    for x, n in ((L, M[0]), (R, M[2])): mos.pack(str(E / "mos" / f"{x}.mos"), [f"{t}/{n}"])
    mos.pack(str(E / "fet" / F), [f"{t}/{n}" for n in M])
    mos.unpack(str(E / "fet" / F), t + "/o"); got = {n: Path(t, "o", n).read_text().splitlines() for n in M}
    side = {}
    for x, n in ((L, M[0]), (R, M[2])): mos.unpack(str(E / "mos" / f"{x}.mos"), f"{t}/{x}"); side[n] = Path(t, x, n).read_text().splitlines()
b = [hashlib.sha1(mos.obj((E / "mos" / f"{x}.mos").read_bytes())).hexdigest() for x in (L, R)]
(E / "fet/mos.fet.mos").write_text(f"{b[0]}\nfet\n{b[1]}\n")
(E / "padding/members").write_text(f"{L}\n{R}\n")
(E / "paddling/forward").write_text(f"{L}\nmos\nfet\nmos\n{R}\n"); (E / "paddling/reverse").write_text(f"{R}\nmos\nfet\nmos\n{L}\n")
say("mos.fet|forward", [got[n] for n in M] == [SNIP[n] for n in M], F)
say("mos.fet|reverse", [got[n] for n in M[::-1]] == [SNIP[n] for n in M[::-1]], F)
say("mos|sides", all(side[n] == SNIP[n] for n in side), f"{L}.mos + {R}.mos")
# live, forward: the container takes ROOT and ENV from the namespace
reg = dict(l.split("|")[2:4] for l in ymlc.splitlines() if l.startswith("CHNK|reg|"))
print(f"CHNK|live|forward|{L}->{R}|head={head[:7]}|ROOT={reg['ROOT']}|ENV={reg['ENV']}")
# live, reverse: the container answers from inside ymlc.pack, with those values and the .els of this connection
with tempfile.TemporaryDirectory() as t:
    for n in ("ymlc.pack", "ymlc.pack.head"): shutil.copy(Path(sys.argv[1], n), t)
    shutil.copy(H / "ymlc.sh", t)
    Path(t, "s.sh").write_text('''cp -r "$CONNECT_ELS" "$els"; set +e
printf 'CHNK|reg|ROOT|%s|T\\nCHNK|reg|ENV|%s|T\\nCHNK|ctx|namespace|%s\\n' "$ROOT" "$ENV" "$NAMESPACE"
export elihu3tz="$PWD"
bash -lc 'cat "$elihu3tz/$els/fet/mos.fet.mos"' -l; echo "READ|$?"
bash -lc '$elihu3tz/$els' -l >/dev/null 2>&1; echo "HIS|$?"
''')
    p = run("bash", f"{t}/ymlc.sh", f"{t}/s.sh", env={**os.environ, "els": reg["ENV"], "CONNECT_ELS": str(E)})
out = p.stdout.splitlines()
for s in SNIP[M[0]][:3]: say(f"live|reverse|{R}->{L}", s in out and s in src[M[0]], s)
say("live|reverse|mos.fet.mos read through $elihu3tz/$els", "\n".join([*b[:1], "fet", b[1]]) in p.stdout and "READ|0" in out, f"shell exit={p.returncode}")
print("CHNK|command|bash -lc '$elihu3tz/$els' -l|exit=" + next((l[4:] for l in out if l.startswith("HIS|")), "none"))
rc = 125 if bad else 0; print(f"CHNK|connect|{L} mos fet mos {R}|exit={rc}"); sys.exit(rc)
