// check.mjs -- starts node_adapter.mjs, asks it over HTTP and compares each answer with its source.
// exit 0 = every compared pair is equal, exit 1 = at least one differs.
import { spawn, spawnSync } from "node:child_process";
import { mkdtempSync, readFileSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { createHash } from "node:crypto";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";

const HERE = dirname(fileURLToPath(import.meta.url));
const REPO = process.env.REPO_ROOT ?? join(HERE, "..");
const PORTS = (process.env.PORTS ?? "8762,404,444").split(",").map(Number);
const BASE = `http://127.0.0.1:${PORTS[0]}`;
const hash = (alg, b) => createHash(alg).update(b).digest("hex");
const say = (...a) => console.log(["CHNK", "adapter", ...a].join("|"));
let differ = 0;
const eq = (what, got, want) => { if (got !== want) differ++; say(what, `${got} ${got === want ? "==" : "!="} ${want}`); };
// node's fetch refuses some ports, http.request does not
import http from "node:http";
const ask = (url, method = "GET") => new Promise((ok, no) => {
  const r = http.request(url, { method, timeout: 20000 }, (res) => {
    const c = []; res.on("data", (d) => c.push(d)); res.on("error", no);
    res.on("end", () => ok({ code: res.statusCode, headers: res.headers, body: Buffer.concat(c) }));
  });
  r.on("timeout", () => r.destroy(new Error("timeout"))); r.on("error", no); r.end();
});

const p = spawn(process.execPath, [join(HERE, "node_adapter.mjs")], { stdio: ["ignore", "inherit", "pipe"] });
let up = 0;
await new Promise((ok, no) => {
  p.stderr.on("data", (d) => { process.stdout.write(d); up += (String(d).match(/listen\|http/g) ?? []).length; if (up === PORTS.length) ok(); });
  p.on("exit", (c) => no(new Error(`adapter exit=${c}`)));
  setTimeout(() => no(new Error("adapter did not listen in 15s")), 15000).unref();
});

try {
  const hs = readFileSync(join(REPO, "mount-haskell/ElsRuntimeBridge.hs"), "utf8");
  const st = await ask(`${BASE}/els_status`);
  const s = JSON.parse(st.body);
  say("GET /els_status", st.code, `environment=${s.environment}`, `head=${s.head.slice(0, 7)}`);
  (await ask(`${BASE}/root`)).body.toString().trim().split("\n").forEach((l) => say("root", l));
  eq("uuid", s.root.uuid, s.uuid5.uri);
  eq("namespace.uuid", s.root["namespace.uuid"], s.uuid5["namespace.URI"]);
  eq("root lines in ElsRuntimeBridge.hs", String(hs.includes(s.root.uuid) && hs.includes(s.root["namespace.uuid"])), "true");
  eq("GET junction", (await ask(BASE + s.junction)).code, 200);
  // namespace_status in its .mos envelope, saved as received and handed to the fuse
  const nsPath = s.junction.replace(/els_status$/, "namespace_status");
  const mos = await ask(BASE + nsPath), pinned = readFileSync(join(HERE, "mos/namespace_status.mos"));
  eq("GET " + nsPath, mos.code, 200);
  say("namespace_status", mos.headers["x-els-envelope"], `bytes=${mos.body.length}`);
  eq("namespace_status.mos|md5", hash("md5", mos.body), hash("md5", pinned));
  eq("namespace_status.mos|sha2", hash("sha256", mos.body), hash("sha256", pinned));
  const got = join(mkdtempSync(join(tmpdir(), "mos-")), "namespace_status.mos");
  writeFileSync(got, mos.body);
  const fuse = spawnSync("python3", ["-I", join(HERE, "mos/fuse.py"), "check", got], { encoding: "utf8", env: { ...process.env, REPO_ROOT: REPO } });
  process.stdout.write(fuse.stdout + fuse.stderr);
  eq("fuse exit", fuse.status, 0);
  const x = hash("md5", readFileSync(join(REPO, "gate/channel.x")));
  for (const e of s.root.endpoints) {
    const url = e.replace("<host>", s.adapter.address);
    const r = await ask(url);
    eq(`${e} -> ${url} ${r.code} md5`, hash("md5", r.body), x);
  }
  for (const c of s.clk) {
    const r = await ask(`${BASE}/clk/${encodeURIComponent(c.name)}`);
    if (!c.here) { eq(`clk|${c.name}|listed only`, r.code, 404); continue; }
    eq(`clk|${c.name}|${r.code}|md5`, hash("md5", r.body), c.md5);
    eq(`clk|${c.name}|${r.code}|sha2`, hash("sha256", r.body), c.sha2);
  }
  eq("POST /els_status", (await ask(`${BASE}/els_status`, "POST")).code, 405);
  eq("GET /clk/../node_adapter.mjs", (await ask(`${BASE}/clk/..%2Fnode_adapter.mjs`)).code, 404);
  eq("GET /clk/%", (await ask(`${BASE}/clk/%`)).code, 404);
  say("tunnel", s.tunnel);
} finally {
  p.removeAllListeners("exit"); p.kill();
}
say("differ", differ);
process.exit(differ ? 1 : 0);
