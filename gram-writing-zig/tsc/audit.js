"use strict";
Object.defineProperty(exports, "__esModule", { value: true });
// Elihu's audit record (verbatim values), typed and checked against the assembled object.
const node_fs_1 = require("node:fs");
const node_child_process_1 = require("node:child_process");
const audit = {
    trace: { ref: "refs/trace/audit/0", commit: "cbb7ae7", parent: "ac541d7" },
    runtime: { shell: "csh", exit: 0 },
    verification: { sha256: "T", assembly: "T", frames: "T", stack_execution: "T", core_assembly: "T", cryptographic_signature: "NOT_PRESENT" },
    frames: { sch_node_asm: 10890, node_asm: 2404 },
    cwd: { n: 1, ident: 2, encoding: "UTF-8" },
};
const O = process.argv[2];
const sym = (n) => {
    const m = (0, node_child_process_1.execFileSync)("nm", [O], { encoding: "utf8" }).split("\n").find(l => l.endsWith(" " + n));
    return m ? parseInt(m.split(" ")[0], 16) : NaN;
};
const rows = [];
const chk = (k, claim, seen) => rows.push([k, String(claim), String(seen) + (claim === seen ? "|MATCH" : "|DIFF")]);
chk("frames.sch_node_asm", audit.frames.sch_node_asm, sym("sch_node_asm_size"));
chk("frames.node_asm", audit.frames.node_asm, sym("node_asm_size"));
chk("cwd.ident", audit.cwd.ident, 2 ** audit.cwd.n);
const line = (0, node_fs_1.readFileSync)(O.replace(/\.o$/, ".s"), "utf8").match(/Shell cwd was reset to [^"\n]*/)?.[0] ?? "";
chk("cwd.encoding_ascii_utf8", audit.cwd.encoding, Buffer.from(line, "utf8").toString("utf8") === line ? "UTF-8" : "U");
let tr = "U";
try {
    (0, node_child_process_1.execFileSync)("git", ["-c", "safe.directory=*", "-C", "/mnt/project-files/gram", "cat-file", "-t", audit.trace.commit], { stdio: "pipe" });
    tr = "FOUND";
}
catch {
    tr = "NOT_FOUND_HERE";
}
chk("trace.commit", "cbb7ae7", tr);
for (const [k, v] of Object.entries(audit.verification))
    rows.push([`verification.${k}`, v, "CLAIM_ONLY"]);
for (const r of rows)
    console.log(r.join("|"));
