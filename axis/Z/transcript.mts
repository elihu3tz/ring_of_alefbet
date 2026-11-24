// transcript.mts — join what ל deleted in this session (grep on the session transcript) to the gitignore axis.
// Input:  the user's gitignore (kept byte for byte, first), the history axis (axis.gitignore from build.mts), the transcript .jsonl
// Output: the joined file; nothing above the user's last line is changed (raw_mutation = false)
//   rm / git rm of a path inside a repo  → an anchored pattern, unless the user's file keeps it with "# not(ignore)"
//   rm of a scratch path (outside any repo) → comment only: a gitignore cannot reach outside its repository
//   a line taken out by Edit              → comment only: Z = SHA3-256 under git's blob rule of the removed text; Y = the transcript
//   git branch -D / reset                 → comment only
// Run: node --experimental-strip-types axis/Z/transcript.mts <user.gitignore> <history axis.gitignore> <transcript.jsonl> <out>
import { readFileSync, writeFileSync } from "node:fs";
import { createHash } from "node:crypto";
import { execFileSync } from "node:child_process";

const [userPath, historyPath, transcriptPath, outPath] = process.argv.slice(2);
const user = readFileSync(userPath);
const history = readFileSync(historyPath, "utf8");
const sha3blob = (s: string) => { const b = Buffer.from(s, "utf8"); return createHash("sha3-256").update(Buffer.concat([Buffer.from(`blob ${b.length}\0`), b])).digest("hex"); };
const kept = new Set([...user.toString("utf8").matchAll(/^# not\(ignore\) (\S+)/gm)].map(m => m[1]));

type Ev = { ts: string; kind: string; what: string; file?: string };
const ev: Ev[] = [];
for (const line of readFileSync(transcriptPath, "utf8").split("\n")) {
  let e: any; try { e = JSON.parse(line); } catch { continue; }
  if (e.type !== "assistant") { continue; }
  for (const c of e.message?.content ?? []) {
    if (c?.type !== "tool_use") { continue; }
    const ts = String(e.timestamp ?? "").slice(0, 16), i = c.input ?? {};
    if (c.name === "Bash") {
      const cmd: string = i.command ?? "";
      for (const m of cmd.matchAll(/\bgit rm\s+(?:-\w+\s+)*([^;&|\n]+)/g)) { for (const p of m[1].replace(/2>\/dev\/null/, "").trim().split(/\s+/)) { ev.push({ ts, kind: "git rm", what: p }); } }
      for (const m of cmd.matchAll(/(?<![\w-])rm\s+(?:-\w+\s+)*([^;&|\n]+)/g)) {
        for (const p of m[1].replace(/2>\/dev\/null/, "").trim().split(/\s+/)) { if (p && !/^['"{}+]|^EXIT|^--|^python|^<</.test(p)) { ev.push({ ts, kind: "rm", what: p }); } }
      }
      for (const m of cmd.matchAll(/git (branch -D \S+|reset[^;&|\n]*)/g)) { ev.push({ ts, kind: "git", what: m[1].replace(/\s*-q\b/g, "").replace(/2>\/dev\/null/, "").trim() }); }
    }
    if (c.name === "Edit") {
      const gone = String(i.old_string ?? "").split("\n").filter((l: string) => l.trim() && !String(i.new_string ?? "").split("\n").includes(l));
      if (gone.length) { ev.push({ ts, kind: "edit", what: gone.join("\n"), file: String(i.file_path ?? "").replace(/^.*ring_of_alefbet\//, "") }); }
    }
  }
}

const out: string[] = ["", "# ── axis.Z · history: paths deleted in git on every branch (build.mts) ──", ...history.split("\n").filter(l => !/^# axis\.Z|^# role|^# identity|^# raw_mutation|^# each entry/.test(l))];
out.push("", "# ── axis.Z · transcript: what ל deleted in this session (grep on the transcript) ──");
out.push("# Y = the transcript record; patterns only for paths inside a repository; scratch paths and edited-out lines stay as comments");
const seen = new Set<string>();
for (const x of ev) {
  const key = x.kind + "\t" + x.what + "\t" + (x.file ?? "");
  if (seen.has(key)) { continue; }                                  // the same rm repeated in a loop is one entry
  seen.add(key);
  if (x.kind === "edit") {
    out.push(`# edit ${x.ts} ${x.file} · ${x.what.split("\n").length} line(s) out · Z ${sha3blob(x.what)}`);
    continue;
  }
  if (x.kind === "git") { out.push(`# git ${x.ts} ${x.what}`); continue; }
  const p = x.what.replace(/^\.\//, "");
  if (/^-|^\.$|[$"'\\]|^\{\}$/.test(p)) { continue; }               // a flag, ".", a shell variable or a quote: not a path
  const scratch = /^\/|^\.\.|scratchpad/.test(p);
  const inRepo = !scratch && execFileSync("git", ["log", "--remotes=all", "--format=%h", "-1", "--", p]).toString().trim() !== "";
  const base = p.replace(/\/$/, "") + (p.endsWith("__pycache__") ? "/" : "");
  if (scratch) { out.push(`# ${x.kind} ${x.ts} ${p} · outside the repository, no pattern`); continue; }
  if (kept.has(base) || kept.has(base.replace(/^.*\//, ""))) {
    out.push(`# not(ignore) ${base} -- ${x.kind} by ל at ${x.ts}; the user's rule above keeps it`);
    continue;
  }
  if (!inRepo) { out.push(`# ${x.kind} ${x.ts} ${p} · never in this repository's history (cwd was elsewhere), no pattern`); continue; }
  out.push(`# ${x.kind} ${x.ts}`, "/" + p.replace(/([\\*?[\]!# ])/g, "\\$1"));
}
writeFileSync(outPath, Buffer.concat([user, Buffer.from(out.join("\n") + "\n", "utf8")]));
console.log(`events ${ev.length}, unique ${seen.size}, user bytes kept ${user.length}`);
