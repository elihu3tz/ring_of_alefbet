// node_adapter.mjs -- the Node adapter of @els-elihu3tz, run inside .els.
// Continues node_adapter.mjs of 2026-12-23 (same junction, port 8762, GET only).
// Reads the root from mount-haskell/ElsRuntimeBridge.hs and the clock files from clk.manifest.tsv.
// Runs no command and writes no file.
import http from "node:http";
import { execFileSync } from "node:child_process";
import { readFileSync, existsSync } from "node:fs";
import { createHash } from "node:crypto";
import { inflateSync } from "node:zlib";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const HERE = dirname(fileURLToPath(import.meta.url));
const REPO = process.env.REPO_ROOT ?? join(HERE, "..");
const CLK = process.env.CLK_DIR ?? join(HERE, "clk");
const ADDRESS = "127.0.0.1";
const PORTS = (process.env.PORTS ?? "8762,404,444").split(",").map(Number);
const LINK = "/asdk_app_sites_83b74956ae44819185fbe5d4d17cd5b2/link_6b2ad80b57b481919a75986a226a7e0e";
const JUNCTION = `${LINK}/els_status`;
const NAMESPACE = `${LINK}/namespace_status`;
const MOS = join(HERE, "mos/namespace_status.mos");
const GATE = "/gate/channel.x";

const hash = (alg, b) => createHash(alg).update(b).digest("hex");

// RFC 4122 uuid5 under NAMESPACE_URL
function uuid5(uri) {
  const ns = Buffer.from("6ba7b8119dad11d180b400c04fd430c8", "hex");
  const h = createHash("sha1").update(ns).update(uri).digest().subarray(0, 16);
  h[6] = (h[6] & 0x0f) | 0x50;
  h[8] = (h[8] & 0x3f) | 0x80;
  return h.toString("hex").replace(/^(.{8})(.{4})(.{4})(.{4})(.{12})$/, "$1-$2-$3-$4-$5");
}

// srcAsdk is the root's text written as a POSIX regex; undo the escapes to get the lines back.
function readRoot() {
  const hs = readFileSync(join(REPO, "mount-haskell/ElsRuntimeBridge.hs"), "utf8");
  const m = hs.match(/^srcAsdk =\n"\^(.*)\$"$/m);
  if (!m) throw new Error("srcAsdk not found in ElsRuntimeBridge.hs");
  const lines = m[1]
    .replace(/\[\[:space:\]\]\+?/g, "\n")
    .replace(/\[\[:blank:\]\]\*?/g, " ")
    .replace(/\\\./g, ".")
    .trim().split("\n").map((l) => l.trim().replace(/ +/g, " "));
  const fields = {}, endpoints = [];
  for (const l of lines) {
    const kv = l.match(/^(\S+) = (.*)$/);
    if (kv) fields[kv[1]] = kv[2]; else endpoints.push(l);
  }
  return { lines, fields, endpoints };
}

// MOS1, layout of mount-haskell/mos.py: "MOS1" | u8 names length | names joined by "|" |
// sha1 of entry 1 | u32 BE length of entry 1 | one zlib git blob object per name.
function openMos(b) {
  if (b.toString("latin1", 0, 4) !== "MOS1") throw new Error("not MOS1");
  let p = 5 + b[4];
  const names = b.toString("utf8", 5, p).split("|");
  const sha1 = b.toString("hex", p, p + 20), length = b.readUInt32BE(p + 20);
  p += 24;
  return names.map((name, i) => {
    const { buffer, engine } = inflateSync(b.subarray(p), { info: true });
    p += engine.bytesWritten;
    if (i === 0 && (hash("sha1", buffer) !== sha1 || buffer.length !== length)) throw new Error("MOS1 entry 1 differs from its header");
    return { name, body: buffer.subarray(buffer.indexOf(0) + 1) };
  });
}

function readClocks() {
  const rows = readFileSync(join(HERE, "clk.manifest.tsv"), "utf8").trim().split("\n").slice(1);
  return new Map(rows.map((r) => {
    const [name, type, moment, bytes, md5, sha2] = r.split("\t");
    return [name, { name, type, moment, bytes: Number(bytes), md5, sha2, here: existsSync(join(CLK, name)) }];
  }));
}

const root = readRoot();
const clocks = readClocks();
const gate = readFileSync(join(REPO, "gate/channel.x"));
const head = execFileSync("git", ["-C", REPO, "rev-parse", "HEAD"], { encoding: "utf8" }).trim();

const status = (port) => ({
  namespace: "@els-elihu3tz",
  junction: JUNCTION,
  environment: process.env.ELS_ENV ?? null,
  run: process.env.GITHUB_RUN_ID
    ? `https://api.github.com/repos/${process.env.GITHUB_REPOSITORY}/actions/runs/${process.env.GITHUB_RUN_ID}` : null,
  head,
  root: { ...root.fields, endpoints: root.endpoints },
  uuid5: { uri: uuid5(root.fields.uri), "namespace.URI": uuid5(root.fields["namespace.URI"]) },
  adapter: { address: ADDRESS, port, ports: PORTS },
  tunnel: readFileSync(join(REPO, "mount-chnk/mount.chnk"), "utf8").match(/^CHNK\|tunnel\|(.*)$/m)?.[1] ?? null,
  clk: [...clocks.values()],
});

// The namespace fields of the root, as written there.
const namespaceStatus = () => {
  const f = root.fields;
  return JSON.stringify({
    path: NAMESPACE, source: "mount-haskell/ElsRuntimeBridge.hs",
    "namespace.URI": f["namespace.URI"], "namespace.uuid": f["namespace.uuid"],
    name: f.name, runtime: f.runtime, root: f.root, uri: f.uri, uuid: f.uuid,
    "els.env_id": f["els.env_id"], "els.server_uri": f["els.server_uri"], "els.uuid": f["els.uuid"],
    endpoints: root.endpoints,
  }, null, 1) + "\n";
};

const handler = (req, res) => {
  const send = (code, type, body, extra = {}) => {
    res.writeHead(code, { "Content-Type": type, "Content-Length": Buffer.byteLength(body),
      "X-ELS-Adapter": "node", "X-ELS-Head": head.slice(0, 7), ...extra });
    res.end(body);
  };
  const json = (code, o) => send(code, "application/json", JSON.stringify(o, null, 1) + "\n");
  if (req.method !== "GET") return json(405, { error: "GET only", junction: JUNCTION });
  try {
    if (req.url === JUNCTION || req.url === "/els_status") return json(200, status(req.socket.localPort));
    if (req.url === NAMESPACE || req.url === "/namespace_status") {
      const b = readFileSync(MOS), body = openMos(b)[0].body.toString("utf8");
      if (body !== namespaceStatus()) return json(500, { error: "namespace_status.mos differs from the root" });
      return send(200, "application/octet-stream", b, { "X-ELS-Envelope": "MOS1", "X-MD5": hash("md5", b), "X-SHA2": hash("sha256", b) });
    }
    if (req.url === "/namespace_status.json") return send(200, "application/json", namespaceStatus());
    if (req.url === "/root") return send(200, "text/plain; charset=utf-8", root.lines.join("\n") + "\n");
    if (req.url === GATE) return send(200, "text/plain; charset=utf-8", gate);   // the file's text, not its run
    if (req.url === "/clk") return json(200, [...clocks.values()]);
    const c = req.url.startsWith("/clk/") && clocks.get(decodeURIComponent(req.url.slice(5)));
    if (c && c.here) {
      const b = readFileSync(join(CLK, c.name));
      return send(200, "application/octet-stream", b, { "X-MD5": hash("md5", b), "X-SHA2": hash("sha256", b) });
    }
    if (c) return json(404, { error: "listed, file not here", ...c });
  } catch (e) {
    return json(e instanceof URIError ? 404 : 500, { error: String(e.message) });
  }
  json(404, { error: "not a junction", junction: JUNCTION });
};

for (const port of PORTS) {
  const s = http.createServer(handler);
  s.on("error", (e) => { console.error(`CHNK|adapter|listen|${ADDRESS}:${port}|${e.code}`); process.exit(1); });
  s.listen(port, ADDRESS, () => console.error(`CHNK|adapter|listen|http://${ADDRESS}:${port}`));
}
