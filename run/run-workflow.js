"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
// run-workflow.ts: the whole run in one tsc shell. Each step is spawned, its exit recorded;
// a failed step does not stop the next. Writes run/run-workflow.yml (ran / failed / not run).
const child_process_1 = require("child_process");
const fs_1 = require("fs");
const OUT = process.argv[2] ?? "out";
(0, fs_1.mkdirSync)(OUT, { recursive: true });
const STEPS = [
    { id: "gram.bash", cmd: ["bash", "gram/gates.sh", "solve"], out: `${OUT}/gram.bash.txt` },
    { id: "sch_k3.R", cmd: ["Rscript", "r/sch_k3.R", `${OUT}/r`] },
    { id: "gram_gates.R", cmd: ["Rscript", "r/gram_gates.R", OUT] },
    { id: "diff.solution.bash", cmd: ["diff", "-u", "gram/solution.txt", `${OUT}/gram.bash.txt`] },
    { id: "diff.solution.R", cmd: ["diff", "-u", "gram/solution.txt", `${OUT}/gram.R.txt`] },
    { id: "diff.r.run.yml", cmd: ["diff", "-u", "r/run.yml", `${OUT}/r/run.yml`] },
];
const rows = [];
for (const s of STEPS) {
    const p = (0, child_process_1.spawnSync)(s.cmd[0], s.cmd.slice(1), { encoding: "utf8", env: { ...process.env, LC_ALL: "C.UTF-8" } });
    const ran = p.error ? 0 : 1;
    const exit = ran ? p.status : null;
    if (s.out && ran)
        (0, fs_1.writeFileSync)(s.out, p.stdout);
    const k3 = exit === null ? "U" : exit === 0 ? "T" : "F";
    const tail = ((p.stdout ?? "") + (p.stderr ?? "") + (p.error ? String(p.error) : "")).trim().split("\n").slice(-3).join(" / ");
    rows.push({ id: s.id, cmd: s.cmd.join(" "), ran, exit, k3, tail });
    console.log(`CHNK|ts|run-workflow|step|${s.id}|${k3}|exit=${exit ?? "none"}`);
}
const q = (s) => `'${s.replace(/'/g, "''")}'`;
const count = (k) => rows.filter(r => r.k3 === k).length;
const y = [".WRITING: YMLC", "RUNTIME: [tsc, node, bash, R]", `node: ${q(process.version)}`,
    `RUN: {T: ${count("T")}, F: ${count("F")}, U: ${count("U")}}`, "STEPS:",
    ...rows.map(r => `  - {id: ${q(r.id)}, cmd: ${q(r.cmd)}, ran: ${r.ran}, exit: ${r.exit ?? "null"}, k3: ${r.k3}, tail: ${q(r.tail)}}`),
    `VERDICT: ${count("F") ? "F" : count("U") ? "U" : "T"}`, "GIT_WRITE: F", ".END: YMLC"];
(0, fs_1.writeFileSync)("run/run-workflow.yml", y.join("\n") + "\n");
console.log(`CHNK|ts|run-workflow|verdict|all|${count("F") ? "F" : count("U") ? "U" : "T"}`);
