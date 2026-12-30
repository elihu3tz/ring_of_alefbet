// ask.mjs <request.json>: the request as the owner sent it (2026-12-30T23:55:32Z), {"args":{},"path":".../els_status"}, asked of node_adapter.mjs
// on 127.0.0.1:8762 inside .els, the form of node-adapter/mos/request.json for namespace_status. args {} = no query. The answer at the full path
// is read against the short /els_status and against the root. exit 0 every line ==, 125 one is !=.
import { spawn } from "node:child_process";
import { readFileSync } from "node:fs";
import { createHash } from "node:crypto";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
const HERE = dirname(fileURLToPath(import.meta.url)), raw = readFileSync(process.argv[2]), req = JSON.parse(raw);
const sha = (b) => createHash("sha256").update(b).digest("hex");
let rc = 0; const say = (...f) => console.log(["CHNK|asdk", ...f].join("|"));
const eq = (n, a, b) => { const e = a === b ? "==" : "!="; if (e === "!=") rc = 125; say(n, `${a} ${e} ${b}`); };
say("request", `bytes=${raw.length}`, `sha256=${sha(raw)}`, `args=${JSON.stringify(req.args)}`, `path=${req.path}`);
const ad = spawn(process.execPath, [join(HERE, "../node_adapter.mjs")], { env: { ...process.env, PORTS: "8762" }, stdio: ["ignore", "pipe", "inherit"] });
const ask = async (p, method = "GET") => { for (let i = 0; i < 50; i++) { try { const r = await fetch(`http://127.0.0.1:8762${p}`, { method }); return { code: r.status, h: r.headers, body: Buffer.from(await r.arrayBuffer()) }; } catch { await new Promise((z) => setTimeout(z, 100)); } } return { code: 0, h: new Headers(), body: Buffer.alloc(0) }; };
try {
  const q = new URLSearchParams(req.args).toString(), a = await ask(req.path + (q ? `?${q}` : "")), s = await ask("/els_status");
  eq("GET request.path|code", a.code, 200);
  const j = JSON.parse(a.body.toString("utf8"));
  say("els_status", `environment=${j.environment}`, `head=${String(j.head).slice(0, 7)}`, `X-ELS-Head=${a.h.get("x-els-head")}`, `junction=${j.junction}`);
  eq("junction, request.path", j.junction, req.path);
  eq("root.uuid, uuid5 of root.uri", j.root?.uuid, j.uuid5?.uri); eq("namespace.uuid, uuid5 of namespace.URI", j.root?.["namespace.uuid"], j.uuid5?.["namespace.URI"]);
  eq("GET request.path, GET /els_status|sha256 of the body", sha(a.body), sha(s.body));
  eq("POST request.path|code", (await ask(req.path, "POST")).code, 405);
  say("body", `bytes=${a.body.length}`, `sha256=${sha(a.body)}`); process.stdout.write(a.body.toString("utf8").split("\n").map((l) => `CHNK|asdk|body|${l}`).join("\n") + "\n");
} finally { ad.kill(); }
say(`root=${process.env.ROOT ?? "$elihu3tz"}`, "env=$els", `exit=${rc}`); process.exit(rc);
