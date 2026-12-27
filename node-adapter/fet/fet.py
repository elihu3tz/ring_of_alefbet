#!/usr/bin/env python3
"""fet.py: opens the gate of fet.mos. Reads the source and the drain over HTTP, carries the source's
lines into the drain, and reads the gate before and after. The lines are data and are never run.
usage: fet.py [fet.mos]     exit 0 = the gate reads MATCH and every pair is equal, 125 = it does not"""
import hashlib, json, os, re, subprocess, sys, threading, tomllib, urllib.error, urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = Path(os.environ.get("REPO_ROOT") or HERE.parents[1])
FET = Path(sys.argv[1]) if len(sys.argv) > 1 else HERE / "fet.mos"
HTTP = urllib.request.build_opener(urllib.request.ProxyHandler({}))
differ = 0

def say(*a): print("|".join(["CHNK", "fet", *map(str, a)]), flush=True)
def eq(what, got, want):
    global differ
    differ += got != want
    say(what, f"{got} {'==' if got == want else '!='} {want}")
def h(alg, b): return hashlib.new(alg, b).hexdigest()

def ask(uri, body=None, kind=None):
    r = urllib.request.Request(uri, data=body, headers={"Content-Type": kind} if kind else {})
    with HTTP.open(r, timeout=20) as a: return a.status, a.headers, a.read()

def rows(text):
    """one row per line, the form of rest/channel_lines.py"""
    return "".join(json.dumps({"index": i, "line_hex": l.hex(), "line_sha256": h("sha256", l)}) + "\n"
                   for i, l in enumerate(text.splitlines(keepends=True), 1)).encode()

def observe(end):
    """the lines at one end as (count, bytes), or None when nothing answers there"""
    if not re.match(r"http://localhost:\d+/", end["path"]): return None
    try: _, _, b = ask(end["path"])
    except (urllib.error.URLError, OSError): return None
    if end["abi"] == "application/x-ndjson":
        got = [json.loads(l) for l in b.splitlines()]
        lines = [bytes.fromhex(r["line_hex"]) for r in got]
        if any(h("sha256", l) != r["line_sha256"] for l, r in zip(lines, got)): raise ValueError("a row differs from its line_sha256")
        b = b"".join(lines)
        return len(lines), b
    return len(b.splitlines(keepends=True)), b

def gate(fet, when):
    g, s, d = fet["gate"], observe(fet["source"]), observe(fet["drain"])
    name = lambda o: g["missing"] if o is None else g["zero"] if o[0] == 0 else o[0]
    if s is None or d is None: state, delta = g["missing"], g["missing"]
    else:
        delta = d[0] - s[0]
        state = g["match"] if abs(delta) <= g["tolerance"] and d[1] == s[1] else g["conflict"]
    say(when, f"source={name(s)}", f"drain={name(d)}", f"delta={delta}", state)
    return state, s, d

def start(script, port, env):
    p = subprocess.Popen(["node", str(HERE.parent / script)], stderr=subprocess.PIPE, text=True, env={**os.environ, **env})
    up = threading.Event()
    def read():
        for l in p.stderr:
            print(l, end="", flush=True)
            if "listen|http" in l: up.set()
    threading.Thread(target=read, daemon=True).start()
    if not up.wait(15): p.kill(); raise OSError(f"{script} did not listen on {port}")
    return p

def main():
    fet = tomllib.loads(FET.read_text())
    s, d, b = fet["source"], fet["drain"], fet["boundary"]
    say("contract", fet["schema"], fet["id"], f"blob={h('sha1', b'blob %d' % FET.stat().st_size + bytes(1) + FET.read_bytes())[:8]}")
    eq("schema", fet["schema"], "ring-of-ma/fet-mos/1")
    if b["same_quantity_required"]: eq("quantity", d["quantity"], s["quantity"])
    head = subprocess.check_output(["git", "-C", str(REPO), "rev-parse", "--short=7", "HEAD"], text=True).strip()
    kids = []
    try:
        kids.append(start("node_adapter.mjs", 8762, {"PORTS": "8762"}))
        kids.append(start("rest/rest_x.mjs", 8787, {}))
        eq("frame, head of the source", ask(s["path"])[1]["X-ELS-Head"], head)
        gate(fet, "before")
        code, _, answer = ask(d["path"], rows(observe(s)[1]), d["abi"])
        eq(f"source -> drain, POST {d['path']}", code, 200)
        got = json.loads(answer)["received"]
        pinned = (HERE.parent / "rest/x.channel.jsonl").read_bytes()
        eq("rows md5, rest/x.channel.jsonl", got["md5"], h("md5", pinned))
        eq("rows sha2, rest/x.channel.jsonl", got["sha2"], h("sha256", pinned))
        state, a, z = gate(fet, "after")
        eq("gate", state, fet["gate"]["match"])
        eq("md5 drain, source", h("md5", z[1]), h("md5", a[1]))
        eq("sha2 drain, source", h("sha256", z[1]), h("sha256", a[1]))
        eq("md5 source, gate/channel.x", h("md5", a[1]), h("md5", (REPO / "gate/channel.x").read_bytes()))
    finally:
        for p in kids: p.terminate()
    rc = 125 if differ else 0
    say("differ", differ, f"exit={rc}")
    return rc

if __name__ == "__main__":
    try: sys.exit(main())
    except (OSError, ValueError, KeyError, TypeError) as e:
        say(type(e).__name__, str(e)[:160], "exit=125"); sys.exit(125)
