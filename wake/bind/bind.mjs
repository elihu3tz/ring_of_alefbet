// bind.mjs — BIND_AND_COMMIT for every letter: STEP_1 regex on the BIND block, STEP_2 commit in the repo, STEP_3 FRAME64 inside the commit.
// The user's template literal is kept as given for ב (STEP_1a); the per-letter blocks are written without leading spaces (STEP_1b).
import { execFileSync } from "node:child_process";
import { readFileSync } from "node:fs";

const re = /^\[ONLY\]\r?\n\[BIND\r?\n[ \t]*#COMMIT[ \t]*=[ \t]*(?<COMMIT>[a-f0-9]{40})\r?\n[ \t]*#FRAME64[ \t]*=[ \t]*(?<FRAME64>[A-F0-9]{16})\r?\n[ \t]*#SLOT[ \t]*=[ \t]*(?<SLOT>[01x]{3})\r?\n[ \t]*#RAW_MUTATION[ \t]*=[ \t]*F\r?\n[ \t]*#AUTO_APPROVAL[ \t]*=[ \t]*F\r?\n\]\r?\n\[RETURN\]\r?\n-@(?<CTX>[A-Z_0-9]+)\s*$/;

// STEP_1a: the template exactly as in the message (its lines carry the indentation of the message)
const given = `[ONLY]
    [BIND
        #COMMIT = ea39628b77c44fe34966796dfd0d411f5819b5ed
        #FRAME64 = 8C0FFF0000570000
        #SLOT = 111
        #RAW_MUTATION = F
        #AUTO_APPROVAL = F
    ]
    [RETURN]
    -@CTX`;
console.log("STEP_1a given template:", JSON.stringify(re.exec(given)?.groups ?? "NO MATCH"));

const git = (...a) => { try { return execFileSync("git", a, { stdio: ["ignore", "pipe", "pipe"] }).toString().trim(); } catch (e) { return "ERR " + String(e.stderr).trim().split("\n")[0]; } };
const rows = readFileSync(process.argv[2], "utf8").split("\n").filter(l => l && !l.startsWith("#")).map(l => l.split(/\s+/));
const T = b => (b ? "T" : "F");
let all = { fmt: 0, exists: 0, frame: 0 };
console.log("letter commit7 STEP_1 STEP_2 STEP_3  | COMMIT_FORMAT_OK COMMIT_EXISTS FRAME64_IN_COMMIT");
for (const [L, , commit, frame] of rows) {
  const block = `[ONLY]\n[BIND\n    #COMMIT = ${commit}\n    #FRAME64 = ${frame}\n    #SLOT = 111\n    #RAW_MUTATION = F\n    #AUTO_APPROVAL = F\n]\n[RETURN]\n-@CTX`;
  const g = re.exec(block)?.groups;
  const fmt = !!g && g.COMMIT === commit && g.FRAME64 === frame && g.SLOT === "111" && g.CTX === "CTX";
  const type = git("cat-file", "-t", commit);
  const stat = git("show", "--stat", "--format=%h %an", commit).split("\n");
  const exists = type === "commit";
  const grep = git("show", `${commit}:wake.md`).split("\n").map((l, i) => [i + 1, l]).filter(([, l]) => l.includes(frame));
  const inCommit = grep.length > 0 && stat.some(l => l.includes("wake.md"));
  all.fmt += fmt; all.exists += exists; all.frame += inCommit;
  console.log(`${L.padEnd(3)} ${commit.slice(0, 7)} ${fmt ? "match" : "NO MATCH"} ${type.padEnd(6)} wake.md:${grep.map(([i]) => i).join(",") || "-"} | ${T(fmt)} ${T(exists)} ${T(inCommit)}`);
}
console.log(`[RESULT] COMMIT_FORMAT_OK=${all.fmt}/${rows.length} COMMIT_EXISTS=${all.exists}/${rows.length} FRAME64_IN_COMMIT=${all.frame}/${rows.length} BYTE_EQUALITY=U SIGNATURE_VERIFIED=U ONLINE=U`);
