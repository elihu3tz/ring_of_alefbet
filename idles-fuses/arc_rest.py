#!/usr/bin/env python3
"""REST arc between two octal gates, both ways: A -> B -> A. Default 444 <-> 447.
Usage: arc_rest.py [A B] [--blobs DIR] [--base http://127.0.0.1:8080]
With --blobs the 56 fuses are joined too: the state of each station is the kand of its fuses, taken once in
forward and once in reverse order; both must equal the fuse network of fuse_jax.py (its NumPy reference).
Every step is POST /v1/evaluate on the unchanged sch-k3/in/sch_k3.py; without --base it is served here on a free
local port and closed at the end. XOR is the four-NAND form of gate/bad444.spec, one byte at a time (nand8).
Numbers only: no file mode is changed. Exit: 0 all T, 2 otherwise."""
import argparse, json, sys, threading, urllib.request
from http.server import HTTPServer
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "sch-k3" / "in")]
import numpy as np
import fuse_jax as net
import fuse_machine_tpu as m


class Rest:
    def __init__(self, base):
        self.url, self.posts = base.rstrip("/") + "/v1/evaluate", 0
        self.open = urllib.request.build_opener(urllib.request.ProxyHandler({})).open

    def __call__(self, op, **args):
        req = urllib.request.Request(self.url, method="POST", data=json.dumps({"op": op, **args}).encode(),
                                     headers={"Content-Type": "application/json"})
        with self.open(req, timeout=5) as r:
            self.posts += 1
            return json.load(r)["value"]

    def xor(self, a, b):
        def byte(x, y):
            n = self("nand8", a=x, b=y)
            return self("nand8", a=self("nand8", a=x, b=n), b=self("nand8", a=y, b=n))
        return byte(a >> 8, b >> 8) << 8 | byte(a & 255, b & 255)


def fuses(rest, blobs):
    obs = m.read_observations(blobs, "blobs")
    def stations(rows):
        out = dict.fromkeys(net.STATIONS, "T")
        for o in rows:
            name = o["path"].split("/")[0]
            out[name] = rest("kand", a=out[name], b=o["fuse"])
        return out
    forward, back = stations(obs), stations(obs[::-1])
    states = np.array(["FTU".index(o["fuse"]) for o in obs], dtype=np.int32)
    ref = {name: "FTU"[s] for name, s in zip(net.STATIONS, net.reference(states)[6])}
    if not forward == back == ref:
        m.fail("station states differ between REST directions or from the fuse network")
    for name in net.STATIONS:
        m.chnk("rest", "station", name, "forward=" + forward[name], "reverse=" + back[name])
    total = "T"
    for s in forward.values():
        total = rest("kand", a=total, b=s)
    m.chnk("rest", "fuses=56", f"stations={len(forward)}", "network=equal", total)
    return total


def arc(rest, a, b, blobs=None):
    control = rest.xor(a, b)
    forward = rest.xor(a, control)
    back = rest.xor(forward, control)
    states = rest("matchBytes", said=b, got=forward), rest("matchBytes", said=a, got=back)
    ref = m.tensor_ops(np, np.array([a]), np.array([b]), np.array([m.U]))
    if (forward, back) != (int(ref[0][0]), int(ref[1][0])):
        m.fail("REST differs from the fuse machine")
    m.chnk("arc", f"{a:03o}->{b:03o}", f"control={control:03o}", f"got={forward:03o}", states[0])
    m.chnk("arc", f"{b:03o}->{a:03o}", f"control={control:03o}", f"got={back:03o}", states[1])
    both = rest("kand", a=states[0], b=states[1])
    if blobs:
        both = rest("kand", a=both, b=fuses(rest, blobs))
    m.chnk("sum", f"POST={rest.posts}", "fuse_machine=equal", both)
    return 0 if both == "T" else 2


def gate(text):
    value = int(text, 8)
    if not 0 <= value <= 0o777:
        raise argparse.ArgumentTypeError("octal 000..777")
    return value


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("a", type=gate, nargs="?", default=0o444)
    ap.add_argument("b", type=gate, nargs="?", default=0o447)
    ap.add_argument("--blobs", type=Path)
    ap.add_argument("--base")
    o = ap.parse_args()
    if o.base:
        return arc(Rest(o.base), o.a, o.b, o.blobs)
    from sch_k3 import Handler
    class Quiet(Handler):
        def log_message(self, *args): pass
    with HTTPServer(("127.0.0.1", 0), Quiet) as server:
        threading.Thread(target=server.serve_forever, daemon=True).start()
        try:
            return arc(Rest(f"http://127.0.0.1:{server.server_port}"), o.a, o.b, o.blobs)
        finally:
            server.shutdown()


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (RuntimeError, ImportError, OSError, ValueError) as e:
        m.chnk("STOP", type(e).__name__, str(e).replace("\n", " ")[:200]); sys.exit(2)
