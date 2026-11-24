// build.mts — axis.Z: every file ever deleted on any branch, as TEXT on a .txt carrier, listed in a gitignore-syntax file.
//   role         = TEXT
//   carrier      = .txt
//   canonical    = UTF-8, no BOM, line ends as given
//   decode_from  = UTF-8 | UTF-16LE+BOM
//   identity     = Y applied to the canonical bytes: git's blob rule ("blob <len>\0" + bytes), SHA-1 → SHA3-256
//   raw_mutation = false: the original bytes stay on Y (the git blob in history, named by its SHA-1); nothing here replaces them
// Run (after fetching every branch to refs/remotes/all/*): node --experimental-strip-types axis/Z/build.mts axis/Z
import { execFileSync } from "node:child_process";
import { createHash } from "node:crypto";
import { writeFileSync, mkdirSync } from "node:fs";

const out = process.argv[2] ?? "axis/Z";
const git = (...a: string[]) => execFileSync("git", a, { maxBuffer: 1 << 26 });
mkdirSync(out, { recursive: true });

// every deletion: commit + raw path (NUL separated, so Hebrew paths stay as bytes)
const log = git("log", "--remotes=all", "--diff-filter=D", "-z", "--format=@@%H", "--name-only").toString("utf8");
const events: { commit: string; path: string }[] = [];
let cur = "";
for (const tok of log.split("\0").map(t => t.replace(/^\n/, "")).filter(Boolean)) {
  const m = /^@@([0-9a-f]{40})\n?(.*)$/s.exec(tok);
  if (m) { cur = m[1]; if (m[2]) { events.push({ commit: cur, path: m[2] }); } } else { events.push({ commit: cur, path: tok }); }
}

const sha3blob = (b: Buffer) => createHash("sha3-256").update(Buffer.concat([Buffer.from(`blob ${b.length}\0`), b])).digest("hex");
const UTF8_BOM = Buffer.from([0xef, 0xbb, 0xbf]);
function canonical(raw: Buffer): { text: Buffer | null; from: string } {
  if (raw[0] === 0xff && raw[1] === 0xfe) {                       // UTF-16LE + BOM
    const s = raw.subarray(2).toString("utf16le");
    return { text: Buffer.from(s, "utf8"), from: "UTF-16LE+BOM" };
  }
  const body = raw.subarray(0, 3).equals(UTF8_BOM) ? raw.subarray(3) : raw;
  const s = body.toString("utf8");
  if (Buffer.from(s, "utf8").equals(body) && !s.includes("\0")) { return { text: body, from: raw === body ? "UTF-8" : "UTF-8+BOM" }; }
  return { text: null, from: "not text" };
}

const lines: string[] = [
  "# axis.Z — gitignore axis of every deleted path (all branches of elihu3tz/ring_of_alefbet)",
  "# role = TEXT · carrier = .txt · canonical = UTF-8, no BOM, line ends as given · decode_from = UTF-8 | UTF-16LE+BOM",
  "# identity = SHA3-256 of (\"blob <len>\\0\" + canonical bytes), git's Y rule with SHA-1 → SHA3-256",
  "# raw_mutation = false: Y = the original git blob (SHA-1), still in history; Z only adds a canonical copy beside it",
  "# each entry: comment with Y and Z, then the path as an anchored gitignore pattern",
  "",
];
const ledger: string[] = [];
for (const { commit, path } of events) {
  const parent = `${commit}^`;
  const entry = git("ls-tree", parent, "--", path).toString("utf8").trim();   // "<mode> <type> <id>\t<path>"
  const [mode, type, y] = entry.split(/\s+/);
  const del = git("log", "-1", "--format=%h %an %cI", commit).toString().trim();
  let z = "-", from = type === "commit" ? "gitlink" : "", bytes = 0;
  if (type === "blob") {
    const raw = git("cat-file", "blob", y); bytes = raw.length;
    const c = canonical(raw); from = c.from;
    if (c.text) { z = sha3blob(c.text); writeFileSync(`${out}/${z}.txt`, c.text); }
  }
  const pattern = "/" + path.replace(/([\\*?[\]!# ])/g, "\\$1");
  lines.push(`# Y ${type} ${y} (${mode}) · deleted in ${del} · ${bytes} B · decode ${from} · Z ${z === "-" ? "none (no text carrier)" : z + ".txt"}`);
  lines.push(pattern, "");
  ledger.push([path, type, y, z, from, String(bytes), commit.slice(0, 7)].join("\t"));
}
writeFileSync(`${out}/axis.gitignore`, lines.join("\n"));
writeFileSync(`${out}/ledger.tsv`, ["path\ttype\tY\tZ\tdecode\tbytes\tdeleted_in", ...ledger].join("\n") + "\n");
console.log(ledger.join("\n"));

// checks: Z is reproducible from Y, and Y is untouched
for (const l of ledger) {
  const [, type, y, z] = l.split("\t");
  if (type !== "blob" || z === "-") { continue; }
  const again = canonical(git("cat-file", "blob", y)).text!;
  if (sha3blob(again) !== z) { throw new Error("Z not reproducible for " + y); }
}
for (const l of ledger) { const [, type, y] = l.split("\t"); if (type === "blob") { git("cat-file", "-e", y); } }   // every Y blob still present: raw_mutation = false (a gitlink names a commit of another repo, never stored here)
console.log(`entries ${ledger.length}, text carriers ${ledger.filter(l => l.split("\t")[3] !== "-").length}, Z reproducible from Y: T`);
