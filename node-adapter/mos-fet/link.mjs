// link.mjs: Node.jl-Node.js.mos.fet, live in both ways.
//   fet|Node.jl|Node.js|GET http://127.0.0.1:8762/els_status        forward: julia host.jl asks node_adapter.mjs
//   fet|Node.js|Node.jl|julia scripts/Node.jl r-smoke               reverse: node runs Node.jl, as plumbing/run.ts does
// NODEJL = a checkout of ma/main. The exit of each way is communicated; the link answers 0 when both are 0, 125 otherwise.
import { spawn, spawnSync } from "node:child_process";
import { dirname, join } from "node:path";
import { fileURLToPath } from "node:url";
const HERE = dirname(fileURLToPath(import.meta.url)), MA = process.env.NODEJL;
if (!MA) { console.log("CHNK|link|NODEJL|unset|exit=125"); process.exit(125); }
const adapter = spawn(process.execPath, [join(HERE, "../node_adapter.mjs")], { env: { ...process.env, PORTS: "8762" }, stdio: ["ignore", "ignore", "inherit"] });
let up = false;
for (let i = 0; i < 50 && !up; i++) {
  up = await fetch("http://127.0.0.1:8762/els_status").then((r) => r.status === 200, () => false);
  if (!up) await new Promise((r) => setTimeout(r, 100));
}
console.log(`CHNK|link|Node.js|${process.version}|127.0.0.1:8762|${up ? 200 : "UNOBSERVED"}`);
const julia = (args) => {
  const p = spawnSync("julia", ["--startup-file=no", ...args], { stdio: ["ignore", "pipe", "inherit"], encoding: "utf8" });
  process.stdout.write(p.stdout ?? "");
  return { exit: p.error ? 127 : p.status ?? 1, out: p.stdout ?? "" };
};
const forward = up ? julia([join(HERE, "host.jl")]).exit : 125;
console.log(`CHNK|link|forward|Node.jl mos fet mos Node.js|exit=${forward}|communicated`);
const r = julia([`--project=${join(MA, "scripts/NodeRuntime")}`, join(MA, "scripts/Node.jl"), "r-smoke"]);
const said = /^NODE \| embedded R \S+$/m.test(r.out);
console.log(`CHNK|link|reverse|Node.js mos fet mos Node.jl|embedded R ${said ? "==" : "!="} said|exit=${r.exit}|communicated`);
adapter.kill();
const exit = forward === 0 && r.exit === 0 && said ? 0 : 125;
console.log(`CHNK|link|Node.jl-Node.js.mos.fet|exit=${exit}`);
process.exit(exit);
