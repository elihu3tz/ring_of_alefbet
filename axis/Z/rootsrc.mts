// rootsrc.mts — make axis.gitignore agree with ROOT == SRC: no rule may ignore a file that is source on any branch.
//   1. a pattern in the appended axis (after the user's lines) whose path is alive on some branch tip → turned into a comment
//   2. a file alive on some branch that the user's own lines ignore (e.g. *.log ⊃ console.log) → re-included with "!/<path>" at the end
//   the user's lines are not touched (raw_mutation = false); the check after the run must find 0 ignored source files on every branch
// Run: node --experimental-strip-types axis/Z/rootsrc.mts axis/Z/axis.gitignore <user.gitignore>
import { readFileSync, writeFileSync } from "node:fs";
import { execFileSync } from "node:child_process";

const [axisPath, userPath] = process.argv.slice(2);
const user = readFileSync(userPath);
const all = readFileSync(axisPath);
if (!all.subarray(0, user.length).equals(user)) { throw new Error("the user's lines are not at the head of the axis"); }
const git = (args: string[], input?: string) => execFileSync("git", args, { input, maxBuffer: 1 << 26 }).toString("utf8");
const tips = git(["for-each-ref", "--format=%(refname)", "refs/remotes/all"]).trim().split("\n");
const alive = new Map<string, string[]>();                         // path → branches where it is source now
for (const t of tips) { for (const p of git(["ls-tree", "-r", "-z", "--name-only", t]).split("\0").filter(Boolean)) { (alive.get(p) ?? alive.set(p, []).get(p)!).push(t.replace("refs/remotes/all/", "")); } }

// 1. appended patterns that hit living source
const tail = all.subarray(user.length).toString("utf8").split("\n").map(line => {
  if (!line.startsWith("/") ) { return line; }
  const p = line.slice(1).replace(/\\(.)/g, "$1");
  const hit = [...alive.keys()].filter(k => k === p || k.startsWith(p + "/"));
  if (!hit.length) { return line; }
  const where = [...new Set(hit.flatMap(k => alive.get(k)!))];
  return `# ROOT==SRC: ${line} not ignored; source on ${where.length} branch(es): ${where.slice(0, 6).join(" ")}${where.length > 6 ? " …" : ""}`;
});
let text = Buffer.concat([user, Buffer.from(tail.join("\n"), "utf8")]);
writeFileSync(axisPath, text);

// 2. living files the user's own lines still ignore → re-include
const paths = [...alive.keys()];
const ignored = (file: string) => git(["-c", `core.excludesFile=${file}`, "check-ignore", "--no-index", "--stdin", "-z"], paths.join("\0") + "\0")
  .split("\0").filter(Boolean);
let left: string[] = [];
try { left = ignored(axisPath); } catch (e: any) { if (e.status !== 1) { throw e; } }   // status 1 = nothing ignored
if (left.length) {
  const add = ["", "# ── ROOT == SRC: source files the lines above would ignore, taken back in ──",
    ...left.map(p => `!/${p.replace(/([\\*?[\]!# ])/g, "\\$1")}`), ""].join("\n");
  text = Buffer.concat([text, Buffer.from(add, "utf8")]);
  writeFileSync(axisPath, text);
}
let after: string[] = [];
try { after = ignored(axisPath); } catch (e: any) { if (e.status !== 1) { throw e; } }
console.log(`branches ${tips.length}, source paths ${paths.length}, re-included ${left.length}, ignored source after: ${after.length}`);
if (after.length) { console.log(after.join("\n")); process.exit(1); }
