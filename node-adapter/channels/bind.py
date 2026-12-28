#!/usr/bin/env python3
"""bind.py: binds the system of els/node-adapter to the channels of channels.pymlc.
Starts node_adapter.mjs (8762, 404, 444) and rest/rest_x.mjs (8787), asks every uri, and packs the bridge
  namespace (mos/namespace_status.json) | mount-links/mos.fet.mos | gate/channel.x
as bridge.mos: MOS1, one gitblob.zlib per member, layout of mount-haskell/mos.py. Lines are data and are never run.
usage: bind.py [out dir]     exit 0 = every pair is ==, 125 = one is not"""
import hashlib, json, os, subprocess, sys, tempfile, threading, urllib.request, zlib
from pathlib import Path
import yaml
HERE = Path(__file__).resolve().parent; REPO = Path(os.environ.get("REPO_ROOT") or HERE.parents[1]); NODE = REPO / "node-adapter"
OUT = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(tempfile.mkdtemp())
HTTP = urllib.request.build_opener(urllib.request.ProxyHandler({})); differ = 0
h = lambda n, b: hashlib.new(n, b).hexdigest()
obj = lambda b: b"blob %d\0" % len(b) + b
def say(*a): print("|".join(["CHNK", "bind", *map(str, a)]), flush=True)
def eq(what, got, want):
    global differ; differ += got != want; say(what, f"{got} {'==' if got == want else '!='} {want}")
def same(what, a, b): eq(what + "|md5", h("md5", a), h("md5", b)); eq(what + "|sha2", h("sha256", a), h("sha256", b))
def ask(uri, body=None, kind=None):
    with HTTP.open(urllib.request.Request(uri, data=body, headers={"Content-Type": kind} if kind else {}), timeout=20) as a:
        return a.status, a.headers, a.read()
def start(script, ports, env):
    p = subprocess.Popen(["node", str(NODE / script)], stderr=subprocess.PIPE, text=True, env={**os.environ, **env}); left = set(ports); up = threading.Event()
    def read():
        for l in p.stderr:
            print(l, end="", flush=True)
            if "listen|http" in l: left.discard(int(l.rsplit(":", 1)[1]))
            if not left: up.set()
    threading.Thread(target=read, daemon=True).start()
    if not up.wait(15): p.kill(); raise OSError(f"{script} did not listen on {sorted(left)}")
    return p
def main():
    c = yaml.safe_load((HERE / "channels.pymlc").read_text())["channels"]; b = c["bridge"]; kids = []
    channel = (REPO / "gate/channel.x").read_bytes(); ns = json.loads((NODE / "mos/namespace_status.json").read_text())
    head = subprocess.check_output(["git", "-C", str(REPO), "rev-parse", "HEAD"], text=True).strip()
    try:
        kids.append(start("node_adapter.mjs", (8762, 404, 444), {"PORTS": "8762,404,444"})); kids.append(start("rest/rest_x.mjs", (8787,), {}))
        code, _, a = ask(c["adapter"]["uri"]); s = json.loads(a)
        eq(f"adapter|{c['adapter']['uri']}", code, 200); eq("adapter|head", s["head"], head)
        eq("adapter|uuid", s["root"]["uuid"], ns["uuid"]); eq("adapter|namespace.uuid", s["root"]["namespace.uuid"], ns["namespace.uuid"])
        for g in ("gate404", "gate444"):
            code, _, a = ask(c[g]["uri"]); eq(f"{g}|{c[g]['uri']}", code, 200); same(f"{g}|gate/channel.x", a, channel)
        r = c["rest"]; rows = (NODE / "rest/x.channel.jsonl").read_bytes()
        eq(f"rest|POST {r['uri']}", ask(r["uri"], rows, r["media_type"])[0], 200)
        code, hd, a = ask(r["uri"]); eq(f"rest|GET {r['uri']}", code, 200); eq("rest|media_type", hd["Content-Type"], r["media_type"])
        drain = b"".join(bytes.fromhex(json.loads(l)["line_hex"]) for l in a.splitlines()); same("rest|gate/channel.x", drain, channel)
    finally:
        for p in kids: p.terminate()
    M = [(b["from"], (NODE / "mos/namespace_status.json").read_bytes()), (Path(b["ref"]).name, (REPO / b["ref"]).read_bytes()), (b["to"], channel)]
    names = "|".join(".els/ymlc.pack@github.com/elihu3tz.ymlc/" + n for n, _ in M).encode(); first = obj(M[0][1])
    (OUT / "bridge.mos").write_bytes(b"MOS1" + bytes([len(names)]) + names + hashlib.sha1(first).digest() + len(first).to_bytes(4, "big") + b"".join(zlib.compress(obj(x), 9) for _, x in M))
    m = (OUT / "bridge.mos").read_bytes(); p = 5 + m[4] + 24; got = []
    while p < len(m):
        d = zlib.decompressobj(); got.append(d.decompress(m[p:]) + d.flush()); p = len(m) - len(d.unused_data)
    for way, idx in (("forward", (0, 1, 2)), ("reverse", (2, 1, 0))):
        for i in idx: same(f"bridge|{way}|{M[i][0]}|gitblob {h('sha1', got[i])[:8]}", got[i], obj(M[i][1]))
    say("bridge.mos", f"bytes={len(m)}", f"sha1={h('sha1', m)}", f"md5={h('md5', m)}")
    eq("bridge|local_match", drain == channel, b["local_match"])
    eq("bridge|external_binding, els.server_uri on the root", ns["els.server_uri"], b["external_binding"]); say("bridge|tunnel", s["tunnel"])
    rc = 125 if differ else 0; say("differ", differ, f"exit={rc}"); return rc
if __name__ == "__main__": sys.exit(main())
