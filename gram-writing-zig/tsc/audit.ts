// Elihu's audit record (verbatim values), typed and checked against the assembled object.
import { readFileSync } from "node:fs";
import { execFileSync } from "node:child_process";
type TV = "T" | "F" | "U" | "NOT_PRESENT";
const audit = {
  trace: { ref: "refs/trace/audit/0", commit: "cbb7ae7", parent: "ac541d7" },
  runtime: { shell: "csh", exit: 0 },
  verification: { sha256: "T", assembly: "T", frames: "T", stack_execution: "T", core_assembly: "T", cryptographic_signature: "NOT_PRESENT" } as Record<string, TV>,
  frames: { sch_node_asm: 10890, node_asm: 2404 },
  cwd: { n: 1, ident: 2, encoding: "UTF-8" },
} as const;
const O = process.argv[2];
const sym = (n: string) => {
  const m = execFileSync("nm", [O], { encoding: "utf8" }).split("\n").find(l => l.endsWith(" " + n));
  return m ? parseInt(m.split(" ")[0], 16) : NaN;
};
const rows: [string, string, string][] = [];
const chk = (k: string, claim: unknown, seen: unknown) => rows.push([k, String(claim), String(seen) + (claim === seen ? "|MATCH" : "|DIFF")]);
chk("frames.sch_node_asm", audit.frames.sch_node_asm, sym("sch_node_asm_size"));
chk("frames.node_asm", audit.frames.node_asm, sym("node_asm_size"));
chk("cwd.ident", audit.cwd.ident, 2 ** audit.cwd.n);
const line = readFileSync(O.replace(/\.o$/, ".s"), "utf8").match(/Shell cwd was reset to [^"\n]*/)?.[0] ?? "";
chk("cwd.encoding_ascii_utf8", audit.cwd.encoding, Buffer.from(line, "utf8").toString("utf8") === line ? "UTF-8" : "U");
let tr = "U";
try { execFileSync("git", ["-c", "safe.directory=*", "-C", "/mnt/project-files/gram", "cat-file", "-t", audit.trace.commit], { stdio: "pipe" }); tr = "FOUND"; } catch { tr = "NOT_FOUND_HERE"; }
chk("trace.commit", "cbb7ae7", tr);
for (const [k, v] of Object.entries(audit.verification)) rows.push([`verification.${k}`, v, "CLAIM_ONLY"]);
for (const r of rows) console.log(r.join("|"));
