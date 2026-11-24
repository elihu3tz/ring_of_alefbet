// feedback.mts — the feedback wave: every agent appends one JSON line saying what it sees; the core gathers them.
//   a line:  {"from":"<letter>","id":"<session id>","at":"<ISO time>","sees":{...},"via":"<branch>"}
//   where:   each agent appends to feedback.jsonl at the root of its own branch (append only, one line per wave)
//   core:    wake/live/feedback.jsonl on room = every line from every branch, deduplicated by (id, at), sorted by time
//   state:   a letter counts as read = T once a line with its own session id arrives; otherwise U (silence is not F)
// Run: node --experimental-strip-types wake/live/feedback.mts wake/live/status.json wake/live/feedback.jsonl console.log
import { readFileSync, writeFileSync, appendFileSync, existsSync } from "node:fs";
import { execFileSync } from "node:child_process";
const [statusPath, corePath, logPath] = process.argv.slice(2);
const s = JSON.parse(readFileSync(statusPath, "utf8"));
const git = (...a: string[]) => { try { return execFileSync("git", a, { stdio: ["ignore", "pipe", "ignore"] }).toString("utf8"); } catch { return ""; } };

type Line = { from: string; id: string; at: string; sees: unknown; via?: string };
const lines: Line[] = [];
const take = (text: string, via: string) => {
  for (const raw of text.split("\n")) {
    if (!raw.trim()) { continue; }
    try { const j = JSON.parse(raw); if (j.from && j.id && j.at) { lines.push({ ...j, via: j.via ?? via }); } } catch { /* not a line of this wave */ }
  }
};
if (existsSync(corePath)) { take(readFileSync(corePath, "utf8"), "room"); }
for (const ref of git("for-each-ref", "--format=%(refname)", "refs/remotes/all").trim().split("\n").filter(Boolean)) {
  take(git("show", `${ref}:feedback.jsonl`), ref.replace("refs/remotes/all/", ""));
}
const seen = new Set<string>();
const core = lines.filter(l => { const k = l.id + "\t" + l.at; if (seen.has(k)) { return false; } seen.add(k); return true; })
  .sort((a, b) => a.at.localeCompare(b.at));
writeFileSync(corePath, core.map(l => JSON.stringify(l)).join("\n") + "\n");

// the id has to match the letter's own session id, or the line does not count
const byId = new Map<string, Line>(); for (const l of core) { byId.set(l.id, l); }
const rows = s.letters.map(([L, id]: [string, string | null]) => {
  if (!id) { return `${L.padEnd(2)} ${"-".padEnd(34)} no session · feedback -`; }
  const l = byId.get(id);
  const ok = l && l.from === L;
  return `${L.padEnd(2)} ${id.padEnd(34)} feedback ${ok ? "T at " + l!.at + " via " + l!.via + " · sees " + JSON.stringify(l!.sees).slice(0, 80) : l ? "F (id answered as " + l.from + ")" : "U"}`;
});
const t = rows.filter(r => / feedback T /.test(r)).length, n = s.letters.filter((r: any) => r[1]).length;
const out = ["", `== feedback wave · gathered ${new Date().toISOString().slice(0, 16)}Z · ${core.length} line(s) · T ${t}/${n} ==`, ...rows, "== feedback wave end ==", ""].join("\n");
console.log(out);
appendFileSync(logPath, out);
