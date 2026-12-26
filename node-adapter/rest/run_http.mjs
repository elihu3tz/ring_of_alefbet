// run_http.mjs -- sends the requests of a .http file, in its order, and compares what x holds with what was sent.
// usage: node run_http.mjs [x.http]     starts node_adapter.mjs (8762) and rest_x.mjs (8787) for the run
// exit 0 = every answer is 200 and every compared pair is equal
import http from "node:http";
import { spawn } from "node:child_process";
import { readFileSync } from "node:fs";
import { createHash } from "node:crypto";
import { dirname, join, resolve } from "node:path";
import { fileURLToPath } from "node:url";

const HERE = dirname(fileURLToPath(import.meta.url));
const REPO = process.env.REPO_ROOT ?? join(HERE, "../..");
const file = resolve(process.argv[2] ?? join(HERE, "x.http"));
const hash = (alg, b) => createHash(alg).update(b).digest("hex");
const say = (...a) => console.log(["CHNK", "rest", ...a].join("|"));
let differ = 0;
const eq = (what, got, want) => { if (got !== want) differ++; say(what, `${got} ${got === want ? "==" : "!="} ${want}`); };

function parse(text) {
  const vars = {}, reqs = [];
  const sub = (s) => s.replace(/\$(\w+)/g, (m, k) => vars[k] ?? m);
  for (const line of text.split(/\r?\n/)) {
    const v = line.match(/^\$(\w+)\s*=\s*(\S+)\s*$/), r = line.match(/^(GET|POST)\s+(\S+)\s*$/), b = line.match(/^<\s*(\S+)\s*$/), h = line.match(/^([\w-]+):\s*(.+)$/);
    if (v) vars[v[1]] = v[2];
    else if (r) reqs.push({ method: r[1], url: sub(r[2]), headers: {} });
    else if (b) { reqs.at(-1).from = b[1]; reqs.at(-1).body = readFileSync(join(dirname(file), b[1])); }
    else if (h) reqs.at(-1).headers[h[1]] = h[2];
    else if (line.trim()) throw new Error(`line not read: ${line}`);
  }
  for (const r of reqs) if (new URL(r.url).hostname !== "localhost") throw new Error(`not localhost: ${r.url}`);
  return reqs;
}
const ask = ({ method, url, headers, body }) => new Promise((ok, no) => {
  const r = http.request(url, { method, timeout: 20000, headers: { ...headers, ...(body && { "Content-Length": body.length }) } }, (res) => {
    const c = []; res.on("data", (d) => c.push(d)); res.on("error", no);
    res.on("end", () => ok({ code: res.statusCode, headers: res.headers, body: Buffer.concat(c) }));
  });
  r.on("timeout", () => r.destroy(new Error("timeout"))); r.on("error", no); r.end(body);
});
const kids = [];
const up = (script, env = {}) => new Promise((ok, no) => {
  const p = spawn(process.execPath, [script], { stdio: ["ignore", "inherit", "pipe"], env: { ...process.env, ...env } });
  kids.push(p);
  p.stderr.on("data", (d) => { process.stdout.write(d); if (String(d).includes("listen|http")) ok(); });
  p.on("exit", (c) => no(new Error(`${script} exit=${c}`)));
  setTimeout(() => no(new Error(`${script} did not listen in 15s`)), 15000).unref();
});

const reqs = parse(readFileSync(file, "utf8"));
try {
  await up(join(HERE, "../node_adapter.mjs"), { PORTS: "8762" });
  await up(join(HERE, "rest_x.mjs"));
  let sent = Buffer.alloc(0), rest;
  for (const r of reqs) {
    const a = await ask(r);
    eq(`${r.method} ${r.url}`, a.code, 200);
    if (a.code !== 200) { say("answer", a.body.toString().trim().slice(0, 200)); if (r.method === "POST") sent = Buffer.concat([sent, r.body]); continue; }
    if (r.url.endsWith("/els_status")) say("els_status", `uuid=${JSON.parse(a.body).root.uuid}`, `environment=${JSON.parse(a.body).environment}`);
    if (r.method === "GET" && r.url.endsWith("/x")) { rest = r; say("x", `${a.headers["content-type"]}`, `lines=${a.headers["x-lines"]}`); }
    if (r.method === "POST") {
      sent = Buffer.concat([sent, r.body]);
      const got = JSON.parse(a.body).received;
      say(`< ${r.from}`, `lines=${got.lines}`, `bytes=${got.bytes}`);
      eq("received md5", got.md5, hash("md5", r.body));
      eq("received sha2", got.sha2, hash("sha256", r.body));
    }
  }
  const back = await ask(rest);
  eq(`GET ${rest.url} after POST`, back.code, 200);
  say("x", `lines=${back.headers["x-lines"]}`);
  eq("x md5", hash("md5", back.body), hash("md5", sent));
  eq("x sha2", hash("sha256", back.body), hash("sha256", sent));
  if (back.body.length) {
  const channel = Buffer.concat(back.body.toString().trim().split("\n").map((l) => Buffer.from(JSON.parse(l).line_hex ?? "", "hex")));
  eq("lines of x joined, md5 of gate/channel.x", hash("md5", channel), hash("md5", readFileSync(join(REPO, "gate/channel.x"))));
  }
} finally { for (const p of kids) { p.removeAllListeners("exit"); p.kill(); } }
say("differ", differ, `exit=${differ ? 1 : 0}`);
process.exit(differ ? 1 : 0);
