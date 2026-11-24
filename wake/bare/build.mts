// build.mts — turn a GIFT file into a git bare repository by the CTX/REG/CTRL model of ctrl.gift.
// The five operations of the register (ORDER = ACXZV) become git history:
//   A  SELECT_ALL  commit 1: the whole source as one raw blob (FREEZE = String.raw: bytes as they are)
//   C  COPY        commit 2: every question copied to its own blob under its $CATEGORY path; the source stays (SOURCE_MUTATION = F)
//   X  CUT         commit 3: the source blob is removed; only the copies remain (SOURCE_MUTATION = T)
//   Z  UNDO        ref refs/heads/Z → commit 2 (BACKWARD: one step back from X, nothing rewritten)
//   V  PASTE       commit 4: the copies are joined back in ORDER into paste/<name> (FORWARD), plus BASE85 of it;
//                  VERIFY = SHA256+ROUNDTRIP: sha256(paste) = sha256(source) and base85 decodes back to the same bytes.
// Each commit carries a note with the register: which of A C X Z V happened (1), not yet (0).
// Run: node --experimental-strip-types wake/bare/build.mts <source.gift> <spec.gift> <out-dir>
import { readFileSync, rmSync, mkdirSync } from "node:fs";
import { execFileSync } from "node:child_process";
import { createHash } from "node:crypto";
import { basename } from "node:path";

const [srcPath, specPath, out] = process.argv.slice(2);
const src = readFileSync(srcPath), spec = readFileSync(specPath);
const name = basename(srcPath);
rmSync(out, { recursive: true, force: true }); mkdirSync(out, { recursive: true });
const gd = `${out}/.git`;
const env = { ...process.env, GIT_AUTHOR_NAME: "ל", GIT_AUTHOR_EMAIL: "l@localhost", GIT_COMMITTER_NAME: "ל", GIT_COMMITTER_EMAIL: "l@localhost",
  GIT_AUTHOR_DATE: "2026-11-24T00:00:00Z", GIT_COMMITTER_DATE: "2026-11-24T00:00:00Z" };
const git = (args: string[], input?: Buffer | string) =>
  execFileSync("git", ["--git-dir", gd, ...args], { input, env, maxBuffer: 1 << 26 }).toString().trim();
git(["init", "--quiet", "--bare", "-b", "room"]);
const sha256 = (b: Buffer) => createHash("sha256").update(b).digest("hex");

// ── BASE85 (the alphabet git uses for binary patches) ─────────────────────────
const B85 = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz!#$%&()*+-;<=>?@^_`{|}~";
function b85enc(b: Buffer): string {
  let s = "";
  for (let i = 0; i < b.length; i += 4) {
    const n = i + 4 <= b.length ? 4 : b.length - i;
    let v = 0; for (let j = 0; j < 4; j++) { v = v * 256 + (j < n ? b[i + j] : 0); }
    let c = ""; for (let j = 0; j < 5; j++) { c = B85[v % 85] + c; v = Math.floor(v / 85); }
    s += c.slice(0, n + 1);
  }
  return `${b.length}\n${s}\n`;
}
function b85dec(t: string): Buffer {
  const [len, s] = t.split("\n"); const out: number[] = [];
  for (let i = 0; i < s.length; i += 5) {
    const ch = s.slice(i, i + 5).padEnd(5, "~"); let v = 0;
    for (const x of ch) { v = v * 85 + B85.indexOf(x); }
    for (let j = 3; j >= 0; j--) { out.push(Math.floor(v / 256 ** j) % 256); }
  }
  return Buffer.from(out.slice(0, +len));
}

// ── split the source into chunks that join back to the same bytes ───────────
// A chunk starts at a $CATEGORY line, a ::ID:: question or a // comment block after a blank line, and runs to the next start.
const text = src.toString("utf8");
const starts: number[] = [0];
const re = /\n\n(?=\S)/g; let m: RegExpExecArray | null;
while ((m = re.exec(text))) { starts.push(m.index + 2); }
const chunks = starts.map((s, i) => text.slice(s, starts[i + 1] ?? text.length));
let category = "UNCATEGORIZED", n = 0;
const files: { path: string; body: string }[] = [];
for (const c of chunks) {
  const cat = /^\$CATEGORY:\s*(.+)$/m.exec(c); if (cat) { category = cat[1].trim(); }
  const id = /^::([^:]+)::/m.exec(c)?.[1] ?? (cat ? "CATEGORY" : /^\/\//.test(c) ? "COMMENT" : "TEXT");
  files.push({ path: `${category}/${String(++n).padStart(3, "0")}.${id.replace(/[^\w.+-]/g, "_")}.gift`, body: c });
}
if (Buffer.from(files.map(f => f.body).join(""), "utf8").compare(src) !== 0) { throw new Error("split does not join back to the source"); }
const ORDER = files.map(f => f.path).join("\n") + "\n";

// ── trees and commits ────────────────────────────────────────────────────────
type Entry = { path: string; data: Buffer | string };
function tree(entries: Entry[]): string {
  const idx = `${out}/index.tmp`; rmSync(idx, { force: true });
  const e2 = { ...env, GIT_INDEX_FILE: idx };
  for (const e of entries) {
    const blob = execFileSync("git", ["--git-dir", gd, "hash-object", "-w", "--stdin"], { input: e.data, env: e2 }).toString().trim();
    execFileSync("git", ["--git-dir", gd, "update-index", "--add", "--cacheinfo", `100644,${blob},${e.path}`], { env: e2 });
  }
  const t = execFileSync("git", ["--git-dir", gd, "write-tree"], { env: e2 }).toString().trim();
  rmSync(idx, { force: true }); return t;
}
const register = (done: string) => "ORDER = ACXZV\nREG   = " + "ACXZV".split("").map(x => (done.includes(x) ? "1" : "0")).join("") + "\n";
function commit(t: string, msg: string, parent?: string, note?: string): string {
  const c = git(["commit-tree", t, ...(parent ? ["-p", parent] : []), "-m", msg]);
  if (note) { git(["notes", "add", "-m", note, c]); }
  return c;
}
const spec_e: Entry = { path: "CTX/REG/ctrl.gift", data: spec };
const copies: Entry[] = files.map(f => ({ path: f.path, data: f.body }));

const A = commit(tree([spec_e, { path: `source/${name}`, data: src }]),
  `A SELECT_ALL: ${name} as one raw blob (FREEZE = String.raw), HIGHLIGHT = BEBBDE`, undefined,
  register("A") + `SOURCE_SHA256 = ${sha256(src)}\nBYTES = ${src.length}\n`);
const C = commit(tree([spec_e, { path: `source/${name}`, data: src }, ...copies, { path: "ORDER", data: ORDER }]),
  `C COPY: ${files.length} chunks to their $CATEGORY paths, source kept (SOURCE_MUTATION = F)`, A, register("AC") + `CHUNKS = ${files.length}\n`);
const X = commit(tree([spec_e, ...copies, { path: "ORDER", data: ORDER }]),
  `X CUT: source/${name} removed, the copies remain (SOURCE_MUTATION = T)`, C, register("ACX"));
git(["update-ref", "refs/heads/Z", C]);                                   // Z UNDO: back one step from X
const paste = Buffer.from(readFileSync(srcPath).length ? ORDER.trim().split("\n").map(p => files.find(f => f.path === p)!.body).join("") : "", "utf8");
const enc = b85enc(paste), dec = b85dec(enc);
const verify = sha256(paste) === sha256(src) && dec.compare(src) === 0;
const V = commit(tree([spec_e, ...copies, { path: "ORDER", data: ORDER }, { path: `paste/${name}`, data: paste }, { path: `paste/${name}.b85`, data: enc }]),
  `V PASTE: the copies joined in ORDER into paste/${name} (FORWARD); VERIFY = SHA256+ROUNDTRIP = ${verify ? "T" : "F"}`, X,
  register("ACXZV") + `PASTE_SHA256 = ${sha256(paste)}\nSOURCE_SHA256 = ${sha256(src)}\nBASE85_ROUNDTRIP = ${dec.compare(src) === 0 ? "T" : "F"}\nVERIFY = ${verify ? "T" : "F"}\n`);
git(["update-ref", "refs/heads/room", V]);
git(["symbolic-ref", "HEAD", "refs/heads/room"]);
git(["fsck", "--strict"]);
console.log(`A ${A.slice(0, 7)}  C ${C.slice(0, 7)}  X ${X.slice(0, 7)}  Z→${C.slice(0, 7)}  V ${V.slice(0, 7)}`);
console.log(`chunks ${files.length}  source ${src.length} B  sha256 ${sha256(src).slice(0, 16)}  paste ${sha256(paste).slice(0, 16)}  VERIFY ${verify ? "T" : "F"}`);
if (!verify) { process.exit(1); }
