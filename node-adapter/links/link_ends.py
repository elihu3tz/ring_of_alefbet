#!/usr/bin/env python3
"""link_ends.py: the ends of channels/channels.pymlc connected by links, in the form of mount-links/links.py:
  owner 18:40 "וכל קישור עטוף ב.zlib וגitblob"; 18:42 md5 per link, sha2 per connected pair, sha1 over a cycle,
  then sha256 with the complete mount.
Each end is a directory under <els>/links/ends. Its links are hardlinks: bridge.ref (mos.fet.mos) in all five, and
gate/channel.x where the end answered with those bytes. Lines are data and are never run.
usage: link_ends.py [els dir]     exit 0 = every pair is ==, 125 = one is not"""
import hashlib, json, os, shutil, subprocess, sys, threading, urllib.request, zlib
from pathlib import Path
import yaml
HERE = Path(__file__).resolve().parent; REPO = Path(os.environ.get("REPO_ROOT") or HERE.parents[1]); NODE = REPO / "node-adapter"
ELS = Path(sys.argv[1]) if len(sys.argv) > 1 else REPO / ".els"
HTTP = urllib.request.build_opener(urllib.request.ProxyHandler({})); differ = 0
h = lambda n, b: hashlib.new(n, b).hexdigest()
obj = lambda b: b"blob %d\0" % len(b) + b
def say(*a): print("|".join(["CHNK", "links", *map(str, a)]), flush=True)
def eq(what, got, want):
    global differ; differ += got != want; say(what, f"{got} {'==' if got == want else '!='} {want}")
def ask(uri, body=None, kind=None):
    with HTTP.open(urllib.request.Request(uri, data=body, headers={"Content-Type": kind} if kind else {}), timeout=20) as a: return a.status, a.read()
def start(script, ports, env):
    p = subprocess.Popen(["node", str(NODE / script)], stderr=subprocess.PIPE, text=True, env={**os.environ, **env}); left = set(ports); up = threading.Event()
    def read():
        for l in p.stderr:
            if "listen|http" in l: left.discard(int(l.rsplit(":", 1)[1]))
            if not left: up.set()
    threading.Thread(target=read, daemon=True).start()
    if not up.wait(15): p.kill(); raise OSError(f"{script} did not listen on {sorted(left)}")
    return p

def main():
    c = yaml.safe_load((NODE / "channels/channels.pymlc").read_text())["channels"]; b = c["bridge"]
    mos, channel = REPO / b["ref"], REPO / "gate/channel.x"; ns = json.loads((NODE / "mos/namespace_status.json").read_text())
    ends, kids = [e for e in c], []; got = {}
    try:
        kids.append(start("node_adapter.mjs", (8762, 404, 444), {"PORTS": "8762,404,444"})); kids.append(start("rest/rest_x.mjs", (8787,), {}))
        eq("END|rest|POST", ask(c["rest"]["uri"], (NODE / "rest/x.channel.jsonl").read_bytes(), c["rest"]["media_type"])[0], 200)
        for e in ends:
            if e == "bridge": continue
            code, got[e] = ask(c[e]["uri"]); eq(f"END|{e}|{c[e]['uri']}", code, 200)
    finally:
        for p in kids: p.terminate()
    got["rest"] = b"".join(bytes.fromhex(json.loads(l)["line_hex"]) for l in got["rest"].splitlines())
    got["bridge"] = channel.read_bytes()
    root = json.loads(got["adapter"])["root"]
    # wrap: one .zlib and one .gitblob per linked file, as links.py
    base = ELS / "links"; shutil.rmtree(base / "ends", ignore_errors=True); wrap = base / "wrap"; wrap.mkdir(parents=True, exist_ok=True); src = {}
    for m in (mos, channel):
        x = m.read_bytes(); src[m.name] = (m, wrap / f"{m.name}.zlib", wrap / f"{m.name}.gitblob")
        src[m.name][1].write_bytes(zlib.compress(x, 9)); src[m.name][2].write_bytes(zlib.compress(obj(x), 9))
        eq(f"SRC|{m.name}|gitblob sha1", h("sha1", obj(x)), subprocess.check_output(["git", "-C", str(REPO), "rev-parse", f"HEAD:{m.relative_to(REPO)}"], text=True).strip())
    links = {n: [] for n in src}
    for e in ends:
        d = base / "ends" / e; d.mkdir(parents=True)
        for n, files in src.items():
            if n == channel.name:
                if e == "adapter": continue                      # els_status is its own body, not channel.x
                eq(f"END|{e}|answer, {n}|md5", h("md5", got[e]), h("md5", channel.read_bytes()))
            for s, suf in zip(files, ("", ".zlib", ".gitblob")): os.link(s, d / (n + suf))
            same = sum(os.stat(d / (n + suf)).st_ino == os.stat(s).st_ino for s, suf in zip(files, ("", ".zlib", ".gitblob")))
            x = (d / n).read_bytes(); links[n].append((e, x))
            eq(f"LINK|{e}|{n}|inodes", same, 3)
            eq(f"LINK|{e}|{n}|md5", h("md5", x), h("md5", files[0].read_bytes()))
            eq(f"LINK|{e}|{n}|zlib, gitblob", h("sha1", zlib.decompress((d / f"{n}.gitblob").read_bytes())), h("sha1", obj(zlib.decompress((d / f"{n}.zlib").read_bytes()))))
    # the edge between the adapter and the bridge's `from: namespace`
    for k in ("uuid", "namespace.uuid"): eq(f"PAIR|adapter--bridge.from|{k}", root[k], ns[k])
    for n, L in links.items():
        ok = 0
        for (e1, x1), (e2, x2) in zip(L, L[1:] + L[:1]):
            eq(f"PAIR|{n}|{e1}--{e2}|sha2", h("sha256", x1), h("sha256", x2)); ok += x1 == x2
        eq(f"CYCLE|{n}|pairs", ok, len(L))
        c1 = h("sha1", b"".join(h("sha1", obj(x)).encode() for _, x in L)); m = hashlib.sha256(c1.encode())
        for f in ("user.std.in", "mnt.tar"): m.update((REPO / "mount-1223" / f).read_bytes())
        say(f"CYCLE|{n}|links={len(L)}|sha1={c1}|sha256_with_mount={m.hexdigest()}")
    say("bridge", f"receipt={b['receipt']}"); eq("bridge|local_match", got["rest"] == got["bridge"], b["local_match"])
    eq("bridge|external_binding, els.server_uri on the root", ns["els.server_uri"], b["external_binding"])
    rc = 125 if differ else 0; say("differ", differ, f"exit={rc}"); return rc
if __name__ == "__main__":
    try: sys.exit(main())
    except (OSError, ValueError, KeyError) as e: say(type(e).__name__, str(e)[:160], "exit=125"); sys.exit(125)
