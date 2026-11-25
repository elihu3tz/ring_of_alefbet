// commute.mts — .gitignore (I) and .githistory (H) as two complementary fields of one line space.
//   complement : every line ever written to either file sits in exactly one field now:  in(I) = NOT in(H)
//   commutation: moving a line I → H (the flow of 92892f5) and reading the union must give the same set in either order:
//                [I,H] = 0  ⇔  at every commit, (I ∪ H)_parent ⊆ (I ∪ H)_commit  (nothing lost by the move)  and  I ∩ H = ∅ at the tip
//   K3: a line in both fields is U (not F); a line in neither is lost, the commutator's nonzero part, kept with its commit
//   NOT form: "# not(ignore) L -- …" in either file holds L as ¬I (the user kept it from being ignored): present, not lost
//   a line lost at one commit and back at a later one is counted as transient
//   nothing is rewritten: both files are only read (raw_mutation = false)
// Run: node --experimental-strip-types axis/Z/commute.mts [ref=HEAD] > axis/Z/commute.cells
import { execFileSync } from "node:child_process";

const ref = process.argv[2] ?? "HEAD";
const git = (...a: string[]) => { try { return execFileSync("git", a, { maxBuffer: 1 << 27, stdio: ["ignore", "pipe", "ignore"] }).toString("utf8"); } catch { return ""; } };
const raw = (c: string, f: string) => git("show", `${c}:${f}`).replace(/\r/g, "").split("\n").filter(l => l.trim() !== "");
const lines = (c: string, f: string) => { const r = raw(c, f); return new Set([...r, ...r.flatMap(l => { const m = /^# not\(ignore\) (\S+)/.exec(l); return m ? [m[1]] : []; })]); };
const commits = git("log", "--reverse", "--topo-order", "--format=%h", ref, "--", ".gitignore", ".githistory").trim().split("\n").filter(Boolean);

type Fate = { field: "I" | "H" | "IH" | "lost"; born: string; moved?: string; lost?: string };
const fate = new Map<string, Fate>();
let pI = new Set<string>(), pH = new Set<string>();
const steps: string[] = [];
let lostTotal = 0; const lostAt = new Map<string, string>();
for (const c of commits) {
  const I = lines(c, ".gitignore"), H = lines(c, ".githistory");
  let born = 0, moved = 0, back = 0, lost = 0;
  for (const l of [...I, ...H]) { if (!fate.has(l)) { fate.set(l, { field: "I", born: c }); born++; } }
  for (const l of pI) { if (!I.has(l) && H.has(l) && !pH.has(l)) { fate.get(l)!.moved = c; moved++; } }
  for (const l of pH) { if (!H.has(l) && I.has(l) && !pI.has(l)) { back++; } }
  for (const l of new Set([...pI, ...pH])) { if (!I.has(l) && !H.has(l)) { const f = fate.get(l)!; f.lost = c; lostAt.set(l, c); lost++; } }
  for (const l of [...I, ...H]) { delete fate.get(l)!.lost; }                 // a line that comes back is not lost
  const both = [...I].filter(l => H.has(l)).length;
  lostTotal += lost;
  steps.push(`${c} | I ${I.size} | H ${H.size} | born ${born} | I→H ${moved} | H→I ${back} | lost ${lost} | I∩H ${both} | ${lost === 0 ? "commutes" : "commutator ≠ 0"}`);
  pI = I; pH = H;
}
for (const [l, f] of fate) { f.field = f.lost ? "lost" : pI.has(l) && pH.has(l) ? "IH" : pI.has(l) ? "I" : "H"; }

const transient = [...lostAt].filter(([l]) => fate.get(l)!.field !== "lost");
const count = (k: Fate["field"]) => [...fate.values()].filter(f => f.field === k).length;
const out: string[] = [
  "# commute.cells — .gitignore = I, .githistory = H, read on " + ref + " (" + git("rev-parse", "--short", ref).trim() + "); blank lines not counted",
  "# per commit: sizes, lines born, lines that flowed I→H and H→I, lines lost from I ∪ H, overlap I ∩ H",
  ...steps,
  "",
  `# fields at the tip: I only ${count("I")} · H only ${count("H")} · both (U) ${count("IH")} · lost ${count("lost")} · lines ever ${fate.size}`,
  `# complement in(I) = NOT in(H): ${count("IH") === 0 ? "T" : "U (" + count("IH") + " lines in both)"}`,
  `# commutation [I,H] = 0 at the tip: ${count("lost") === 0 && count("IH") === 0 ? "T" : count("lost") === 0 ? "U (nothing lost, overlap stays)" : "F: " + count("lost") + " line(s) in neither field, listed below"}`,
  `# transient (lost at a commit, back later): ${transient.length}${transient.map(([l, c]) => " · " + c + " " + JSON.stringify(l.slice(0, 60))).join("")}`,
  "",
  "# ── both (U): the same line in I and H ──",
  ...[...fate].filter(([, f]) => f.field === "IH").map(([l, f]) => `IH | born ${f.born} | ${l}`),
  "",
  "# ── lost: in neither field at the tip; the bytes are still in git at the commit before 'lost' ──",
  ...[...fate].filter(([, f]) => f.field === "lost").map(([l, f]) => `lost ${f.lost} | born ${f.born} | ${l}`),
];
console.log(out.join("\n"));
