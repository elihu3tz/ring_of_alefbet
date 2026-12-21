"""Read-only HTTP API over the 27 .mos files (stdlib only).
GET /api/letters                 -> index (letter, address, hex, dec, sessions count)
GET /api/letters/{x}             -> @MODEL json of one letter ({x} = letter, hex like E0, or dec like 224)
GET /api/letters/{x}/frame       -> raw OSCAR frame bytes (application/octet-stream)
GET /api/letters/{x}/mos         -> the .mos text
Run: python3 api.py [port]   (binds 127.0.0.1)"""
import http.server, json, os, sys, urllib.parse
HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "mos27")

def load():
    db = {}
    for fn in sorted(os.listdir(HERE)):
        if not fn.endswith(".mos"): continue
        t = open(os.path.join(HERE, fn), encoding="utf-8").read()
        model = json.loads(t.split("@MODEL\n", 1)[1].split("\n@END", 1)[0])
        frame = bytes.fromhex(next(l for l in t.splitlines() if l.startswith("FRAME ")).split()[1])
        L = model["letters"][0]
        db[L["letter"]] = {"model": model, "frame": frame, "mos": t, "file": fn}
    return db

DB = load()
def find(x):
    x = urllib.parse.unquote(x)
    for k, v in DB.items():
        c = v["model"]["letters"][0]["letter_code"]
        if x in (k, c["hex"], c["hex"].lower(), str(c["dec"])): return v
    return None

class H(http.server.BaseHTTPRequestHandler):
    def send(self, code, body, ctype="application/json; charset=utf-8"):
        if isinstance(body, (dict, list)): body = json.dumps(body, ensure_ascii=False, indent=2)
        if isinstance(body, str): body = body.encode("utf-8")
        self.send_response(code); self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)
    def do_GET(self):
        p = [s for s in urllib.parse.urlparse(self.path).path.split("/") if s]
        if p[:2] != ["api", "letters"]: return self.send(404, {"error": "not found"})
        if len(p) == 2:
            return self.send(200, [{"letter": k, "address": v["model"]["letters"][0]["address"],
                **v["model"]["letters"][0]["letter_code"], "sessions": len(v["model"]["letters"][0]["sessions"])} for k, v in DB.items()])
        v = find(p[2])
        if not v: return self.send(404, {"error": "no such letter"})
        if len(p) == 3: return self.send(200, v["model"])
        if p[3] == "frame": return self.send(200, v["frame"], "application/octet-stream")
        if p[3] == "mos": return self.send(200, v["mos"], "text/plain; charset=utf-8")
        return self.send(404, {"error": "not found"})
    def log_message(self, *a): pass

if __name__ == "__main__":
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 8027
    http.server.ThreadingHTTPServer(("127.0.0.1", port), H).serve_forever()
