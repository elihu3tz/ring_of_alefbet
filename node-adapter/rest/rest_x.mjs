// rest_x.mjs -- $rest = http://localhost:8787, one channel: /x
//   GET  /x   200, every line held so far, in order (application/x-ndjson)
//   POST /x   200, application/x-ndjson: each line is one JSON value; the lines are added at the end of x
// The lines are data. Nothing in them is run, opened or written to disk; x lives in memory for one run.
import http from "node:http";
import { createHash } from "node:crypto";

const ADDRESS = "127.0.0.1", PORT = Number(process.env.REST_PORT ?? 8787);
const TYPE = "application/x-ndjson", LIMIT = 16 * 1024 * 1024;
const hash = (alg, b) => createHash(alg).update(b).digest("hex");
const sum = (b, lines) => ({ lines, bytes: b.length, md5: hash("md5", b), sha2: hash("sha256", b) });
let x = Buffer.alloc(0), held = 0;

const server = http.createServer((req, res) => {
  const send = (code, type, body, extra = {}) => {
    res.writeHead(code, { "Content-Type": type, "Content-Length": Buffer.byteLength(body), ...extra });
    res.end(body);
  };
  const json = (code, o, extra) => send(code, "application/json", JSON.stringify(o) + "\n", extra);
  if (req.url !== "/x") return json(404, { error: "not x" });
  if (req.method === "GET") return send(200, TYPE, x, { "X-Lines": held, "X-MD5": hash("md5", x), "X-SHA2": hash("sha256", x) });
  if (req.method !== "POST") return json(405, { error: "GET or POST" }, { Allow: "GET, POST" });
  if ((req.headers["content-type"] ?? "").split(";")[0].trim().toLowerCase() !== TYPE) return json(415, { error: `Content-Type: ${TYPE}` });
  const parts = []; let size = 0;
  req.on("data", (d) => { size += d.length; if (size <= LIMIT) parts.push(d); });
  req.on("end", () => {
    if (size > LIMIT) return json(413, { error: `over ${LIMIT} bytes` });
    let body = Buffer.concat(parts);
    if (body.length && body.at(-1) !== 10) body = Buffer.concat([body, Buffer.from("\n")]);
    const lines = body.toString("utf8").split("\n").slice(0, -1);
    for (const [i, l] of lines.entries()) try { JSON.parse(l); } catch { return json(400, { error: "not JSON", line: i + 1 }); }
    x = Buffer.concat([x, body]); held += lines.length;   // all lines of a POST or none
    json(200, { received: sum(body, lines.length), x: sum(x, held) });
  });
});
server.on("error", (e) => { console.error(`CHNK|rest|listen|${ADDRESS}:${PORT}|${e.code}`); process.exit(1); });
server.listen(PORT, ADDRESS, () => console.error(`CHNK|rest|listen|http://${ADDRESS}:${PORT}`));
