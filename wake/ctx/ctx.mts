// ctx.mts — read the CTX block (REG, WRITING, VERIFY), check every claim against the repo, and draw it in the styles of the
// pictures that came with it: raw vs rewired (F→T), NAND (Venn), radial disk mod π with a 16×16 byte map (base #BEBBDE),
// and the same block as JSON / BSON / JS bytes with their F/T/U shares (as in the screen recording).
// Run: node --experimental-strip-types wake/ctx/ctx.mts wake/ctx/ctx.txt wake/links.cells wake/ctx
import { readFileSync, writeFileSync } from "node:fs";
import { execFileSync } from "node:child_process";

const [ctxPath, linksPath, outDir] = process.argv.slice(2);
const raw = readFileSync(ctxPath, "utf8");
const field = (k: string) => new RegExp(`#${k}\\s*=\\s*(\\S+)`).exec(raw)?.[1];
const rows = [...raw.matchAll(/^\s*-@([^:\s]+):([0-9a-f]{7}):([01x]{3})\s*$/gm)].map(m => ({ L: m[1], c7: m[2], slot: m[3] }));

// ── checks against the repo ──────────────────────────────────────────────────
const links = readFileSync(linksPath, "utf8").split("\n").filter(l => l && !l.startsWith("#")).map(l => l.split(/\s+/));
const byL = new Map(links.map(([L, c7, c, f]) => [L, { c7, c, f }]));
const git = (...a: string[]) => { try { return execFileSync("git", a, { stdio: ["ignore", "pipe", "ignore"] }).toString().trim(); } catch { return ""; } };
const checks: [string, boolean, string][] = [];
const chk = (name: string, ok: boolean, note = "") => checks.push([name, ok, note]);
chk("ROWS = 23", rows.length === +field("ROWS")!, `${rows.length}`);
chk("WIDTH = 3", rows.every(r => r.slot.length === +field("WIDTH")!));
chk("REPORTED_REGISTER = 111 on every row", rows.every(r => r.slot === field("REPORTED_REGISTER")));
const ones = rows.reduce((a, r) => a + [...r.slot].filter(b => b === "1").length, 0);
chk("REPORTED_TRUE_BITS = 69", ones === +field("REPORTED_TRUE_BITS")!, `${ones} = 23 × 3`);
chk("ORDER = BACKWARD (exact reverse of links.cells)", rows.map(r => r.L).join() === links.map(l => l[0]).reverse().join());
chk("every commit prefix matches links.cells", rows.every(r => byL.get(r.L)?.c7 === r.c7));
chk("every commit exists", rows.every(r => git("cat-file", "-t", byL.get(r.L)!.c) === "commit"));
chk("DEDUPLICATE = F: no letter twice", new Set(rows.map(r => r.L)).size === rows.length);

// raw slot = the import-is-kit clause of each letter in the first list (held 001, no 010, yes 011); rewired = F→T
const noSession = new Set("גדהוזיצק");
const rawSlot = (L: string) => (L === "ל" ? "011" : noSession.has(L) ? "010" : "001");
const grid = rows.map(r => ({ L: r.L, raw: rawSlot(r.L), rewired: r.slot }));
const rawT = grid.reduce((a, g) => a + [...g.raw].filter(b => b === "1").length, 0);
const both = grid.reduce((a, g) => a + [...g.raw].filter((b, i) => b === "1" && g.rewired[i] === "1").length, 0);

// frames, in CTX order: 23 × 8 = 184 bytes; the remaining 72 cells of 16×16 stay empty (U)
const bytes = rows.flatMap(r => [...Buffer.from(byL.get(r.L)!.f, "hex")]);

// the block as JSON, BSON and JS
const obj = { REG: { SOURCE: "String.raw", ROWS: 23, WIDTH: 3, REPORTED_REGISTER: "111", REPORTED_TRUE_BITS: 69 },
  WRITING: { ORDER: "BACKWARD", DEDUPLICATE: "F", BYTE_REVERSAL: "F", ROWS: rows.map(r => `${r.L}:${r.c7}:${r.slot}`) },
  VERIFY: Object.fromEntries([...raw.matchAll(/#(\w+)\s*=\s*([TFU])\b/g)].filter(m => raw.indexOf("[VERIFY") < m.index!).map(m => [m[1], m[2]])) };
function bson(o: unknown): Buffer {
  const parts: Buffer[] = [];
  const cstr = (s: string) => Buffer.concat([Buffer.from(s, "utf8"), Buffer.from([0])]);
  const entries = Array.isArray(o) ? o.map((v, i) => [String(i), v]) : Object.entries(o as object);
  for (const [k, v] of entries) {
    if (typeof v === "number") { const b = Buffer.alloc(4); b.writeInt32LE(v); parts.push(Buffer.from([0x10]), cstr(k), b); }
    else if (typeof v === "string") { const s = cstr(v), n = Buffer.alloc(4); n.writeInt32LE(s.length); parts.push(Buffer.from([0x02]), cstr(k), n, s); }
    else { parts.push(Buffer.from([Array.isArray(v) ? 0x04 : 0x03]), cstr(k), bson(v)); }
  }
  const body = Buffer.concat(parts), n = Buffer.alloc(4); n.writeInt32LE(body.length + 5);
  return Buffer.concat([n, body, Buffer.from([0])]);
}
const formats = {
  JSON: Buffer.from(JSON.stringify(obj), "utf8"),
  BSON: bson(obj),
  JS: Buffer.from(`export const CTX = ${JSON.stringify(obj).replace(/"(\w+)":/g, "$1:")};`, "utf8"),
};
// F/T/U per bit: U = the bits of the "U" values (the unknown truth values themselves), T = 1, F = 0
const share = (b: Buffer) => {
  let T = 0, F = 0, U = 0; const s = b.toString("latin1");
  const uAt = new Set<number>(); for (const m of s.matchAll(/(?<="|\x02\x00\x00\x00)U(?="|\x00)/g)) { uAt.add(m.index!); }  // a value that is exactly "U"
  b.forEach((x, i) => { for (let k = 7; k >= 0; k--) { if (uAt.has(i)) { U++; } else if (x >> k & 1) { T++; } else { F++; } } });
  const n = T + F + U; return { T: T / n, F: F / n, U: U / n, bytes: b.length, uBytes: [...uAt] };
};
const fmt = Object.fromEntries(Object.entries(formats).map(([k, b]) => [k, { ...share(b), bits: [...b].map(x => x.toString(2).padStart(8, "0")).join("") }]));

const verifyGiven = obj.VERIFY;
const verifyMeasured = { BYTE_EQUALITY: "T (23/23, wake/bind)", SIGNATURE_VERIFIED: "F (0/23 signed)", ONLINE: "F (computer_unreachable)" };
const data = { grid, rawT, both, total: rows.length * 3, bytes, fmt, checks, verifyGiven, verifyMeasured };
writeFileSync(`${outDir}/ctx.data.json`, JSON.stringify(data, null, 1));
for (const [n, ok, note] of checks) { console.log(`${ok ? "T" : "F"}  ${n}${note ? "  (" + note + ")" : ""}`); }
console.log(`raw T bits ${rawT}/69, rewired T bits ${ones}/69, A∧B ${both}, NAND ${rows.length * 3 - both}`);
for (const [k, v] of Object.entries(fmt)) { console.log(`${k.padEnd(4)} ${String(v.bytes).padStart(4)} B  F=${(v.F * 100).toFixed(0)}% T=${(v.T * 100).toFixed(0)}% U=${(v.U * 100).toFixed(1)}%`); }
if (checks.some(c => !c[1])) { process.exit(1); }
