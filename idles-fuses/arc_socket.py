#!/usr/bin/env python3
"""Socket paths (AF_UNIX) for the REST arc 444 -> 447 -> 444 and the 56 fuses.
Usage: arc_socket.py --dir DIR --blobs DIR [A B]
One path for the arc, DIR/arc.sock, and one per station, DIR/<station>.sock. Each serves the unchanged handler of
sch-k3/in/sch_k3.py. No TCP port is opened. A path is made with mode 600 and removed at the end; an existing path
is never replaced. The states must equal the fuse network of fuse_jax.py. Exit: 0 all T, 2 otherwise."""
import argparse, http.client, json, os, socket, socketserver, sys, threading
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "sch-k3" / "in")]
import numpy as np
import arc_rest
import fuse_jax as net
import fuse_machine_tpu as m
from sch_k3 import Handler


class Quiet(Handler):
    def log_message(self, *args): pass


class Connection(http.client.HTTPConnection):
    def __init__(self, path):
        super().__init__("localhost", timeout=5)
        self.path = path

    def connect(self):
        self.sock = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
        self.sock.settimeout(self.timeout)
        self.sock.connect(self.path)


class SocketRest(arc_rest.Rest):
    def __init__(self, path):
        self.path, self.posts = str(path), 0

    def __call__(self, op, **args):
        c = Connection(self.path)
        try:
            c.request("POST", "/v1/evaluate", json.dumps({"op": op, **args}), {"Content-Type": "application/json"})
            r = c.getresponse()
            body = r.read()
        finally:
            c.close()
        if r.status != 200:
            m.fail(f"{self.path} http={r.status}")
        self.posts += 1
        return json.loads(body)["value"]


class Served:
    def __init__(self, path):
        self.path = path

    def __enter__(self):
        old = os.umask(0o177)
        try:
            self.server = socketserver.UnixStreamServer(str(self.path), Quiet)
        finally:
            os.umask(old)
        threading.Thread(target=self.server.serve_forever, kwargs={"poll_interval": 0.02}, daemon=True).start()
        return SocketRest(self.path)

    def __exit__(self, *error):
        self.server.shutdown()
        self.server.server_close()
        self.path.unlink()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("a", type=arc_rest.gate, nargs="?", default=0o444)
    ap.add_argument("b", type=arc_rest.gate, nargs="?", default=0o447)
    ap.add_argument("--dir", type=Path, required=True)
    ap.add_argument("--blobs", type=Path, required=True)
    o = ap.parse_args()
    o.dir.mkdir(mode=0o700, parents=True, exist_ok=True)
    with Served(o.dir / "arc.sock") as rest:
        code = arc_rest.arc(rest, o.a, o.b)
        m.chnk("socket", "arc.sock", f"POST={rest.posts}", "T" if code == 0 else "F")
    obs = m.read_observations(o.blobs, "blobs")
    states = np.array(["FTU".index(x["fuse"]) for x in obs], dtype=np.int32)
    ref = {name: "FTU"[s] for name, s in zip(net.STATIONS, net.reference(states)[6])}
    total, posts, count = "T" if code == 0 else "F", 0, 0
    for name in net.STATIONS:
        mine = [x["fuse"] for x in obs if x["path"].split("/")[0] == name]
        with Served(o.dir / (name + ".sock")) as rest:
            ways = []
            for row in (mine, mine[::-1]):
                s = "T"
                for x in row:
                    s = rest("kand", a=s, b=x)
                ways.append(s)
            if not ways[0] == ways[1] == ref[name]:
                m.fail("station " + name + " differs from the fuse network")
            total = rest("kand", a=total, b=ways[0])
            posts += rest.posts
        count += len(mine)
        m.chnk("socket", name + ".sock", f"fuses={len(mine)}", "forward=" + ways[0], "reverse=" + ways[1])
    left = len(list(o.dir.glob("*.sock")))
    m.chnk("sum", f"paths={1 + len(net.STATIONS)}", f"fuses={count}", f"POST={posts}", f"left={left}", total)
    return 0 if total == "T" else 2


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (RuntimeError, ImportError, OSError, ValueError) as e:
        m.chnk("STOP", type(e).__name__, str(e).replace("\n", " ")[:200]); sys.exit(2)
