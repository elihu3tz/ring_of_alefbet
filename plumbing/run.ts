// run.ts: the tsc envelope of the hour. Node.jl reports its exit; then pyaml runs hour.py, which reads the time and switches by root.
declare const require: (m: string) => any;
declare const process: any;
const { spawnSync } = require("child_process");
const here: string = process.env.PLUMB, nodejl: string = process.env.NODEJL ?? "";
const STEPS: { id: string; cmd: string[]; communicate?: boolean }[] = [
  { id: "Node.jl", cmd: ["julia", `--project=${nodejl}/scripts/NodeRuntime`, "--startup-file=no", `${here}/host.jl`], communicate: true },
  { id: "pyaml", cmd: ["python3", `${here}/hour.py`] },
];
let worst = 0;
for (const s of STEPS) {
  const p = spawnSync(s.cmd[0], s.cmd.slice(1), { stdio: "inherit" });
  const exit: number = p.error ? 127 : p.status ?? 1;
  console.log(`CHNK|tsc|${s.id}|exit=${exit}${s.communicate ? "|communicated" : ""}`);
  if (!s.communicate && exit !== 0 && worst === 0) worst = exit;
}
process.exit(worst);
