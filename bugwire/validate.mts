// validate.mts — the twelve steps of [GITHUB_VALIDATION_PROPOSED], each answered in the DSL:
//   T = IMPORT is kit   F = IMPORT is KIT   U = IMPORT is msg   (import is kit = INVALID)
// Unknown holds (HOLD), it is never turned into F. One bit out: LET. Exit: 0 = T, 1 = F, 2 = U (hold).
// usage: node validate.mts <msg.ini>   env: COMPARE=T|F|U  RING=<ring-check conclusion>  CHECKOUT=T|F
import { readFileSync } from "node:fs";
import { createHash } from "node:crypto";

type K = "T" | "F" | "U";
const DSL: Record<K, string> = { T: "IMPORT is kit", F: "IMPORT is KIT", U: "IMPORT is msg" };
const and = (...v: K[]): K => (v.includes("F") ? "F" : v.includes("U") ? "U" : "T");
const or = (a: K, b: K): K => (a === "T" || b === "T" ? "T" : a === "U" || b === "U" ? "U" : "F");
const not = (a: K): K => (a === "T" ? "F" : a === "F" ? "T" : "U");
const xor = (a: K, b: K): K => (a === "U" || b === "U" ? "U" : a === b ? "F" : "T");

// ---------- parse: documents end at "EOF = 1"; lines are [SECTION], KEY = VALUE, ; comment, or a lone .name ----------
type Doc = { sections: Map<string, Map<string, string>[]>; bad: string[]; dupSections: string[]; dupKeys: string[] };
function parse(text: string): Doc[] {
  const docs: Doc[] = [];
  let d: Doc = { sections: new Map(), bad: [], dupSections: [], dupKeys: [] };
  let cur: Map<string, string> | null = null;
  text.split(/\r?\n/).forEach((raw, i) => {
    const line = raw.replace(/^‏/, "").trim();
    if (line === "" || line.startsWith(";")) { return; }
    let m: RegExpExecArray | null;
    if ((m = /^\[([A-Za-z0-9_.]+)\]$/.exec(line))) {
      cur = new Map();
      const list = d.sections.get(m[1]) ?? [];
      if (list.length) { d.dupSections.push(m[1]); }
      list.push(cur); d.sections.set(m[1], list);
    } else if ((m = /^([A-Za-z0-9_.]+) = (.*)$/.exec(line)) && cur) {
      if (cur.has(m[1])) { d.dupKeys.push(m[1]); }
      cur.set(m[1], m[2]);
      if (m[1] === "EOF" && m[2] === "1") { docs.push(d); d = { sections: new Map(), bad: [], dupSections: [], dupKeys: [] }; cur = null; }
    } else if (/^\.[a-z]+$/.test(line)) {
      // a lone frame name (.in, .out) starts the next document
    } else { d.bad.push(`${i + 1}: ${line.slice(0, 40)}`); }
  });
  if (d.sections.size) { docs.push(d); }
  return docs;
}
const get = (docs: Doc[], s: string, k: string): string | undefined => {
  for (const d of docs) { for (const sec of d.sections.get(s) ?? []) { if (sec.has(k)) { return sec.get(k); } } }
  return undefined;
};

const text = readFileSync(process.argv[2], "utf8");
const docs = parse(text);
const out: [string, K, string][] = [];
const step = (name: string, v: K, why: string) => out.push([name, v, why]);

// 00 CHECKOUT
step("CHECKOUT", (process.env.CHECKOUT ?? "U") as K, "the runner's checkout of this commit");
// 01 PARSE_MSG
const bad = docs.flatMap(d => d.bad);
step("PARSE_MSG", bad.length ? "F" : "T", bad.length ? `lines not in the grammar: ${bad.slice(0, 3).join(" | ")}` : `${docs.length} documents, every line a section, key = value or comment`);
// 02 VALIDATE_GRAMMAR: no duplicate section or key inside one document (DUPLICATE_DECLARATIONS_REMOVED = REQUIRED)
const dups = docs.flatMap((d, i) => [...d.dupSections.map(s => `doc${i + 1}[${s}]`), ...d.dupKeys.map(k => `doc${i + 1}.${k}`)]);
step("VALIDATE_GRAMMAR", dups.length ? "F" : "T", dups.length ? `duplicate declarations: ${dups.slice(0, 4).join(" ")}` : "no duplicate section or key in a document");
// 03 VALIDATE_CASE_CODES: every clause value is one of the four, and the mapping T/F/U is the DSL's
const clauses = [...text.matchAll(/=\s*((?:IMPORT|import) is \S+)\s*$/gm)].map(m => m[1]);
const known = new Set(["IMPORT is kit", "IMPORT is KIT", "IMPORT is msg", "import is kit"]);
const unknownClauses = clauses.filter(c => !known.has(c));
const map = ["T", "F", "U"].every(k => [get(docs, "TRUTH", k), get(docs, "DSL", k === "T" ? "TRUE" : k === "F" ? "FALSE" : "UNKNOWN")].filter(Boolean).every(v => v === DSL[k as K]));
step("VALIDATE_CASE_CODES", unknownClauses.length || !map ? "F" : "T", `${clauses.length} clauses; outside the four: ${unknownClauses.length}; T/F/U map ${map ? "matches" : "differs"}`);
// 04 VALIDATE_KLEENE: recompute the K3 rows the msg states; none stated -> U
const K3 = ["F", "U", "T"] as const;
const tables: Record<string, (a: K, b: K) => K> = { KLEENE_AND: and, KLEENE_OR: or, KLEENE_XOR: xor, KLEENE_NAND: (a, b) => not(and(a, b)) };
let kSeen = 0, kBad = 0;
for (const [name, f] of Object.entries(tables)) {
  for (const a of K3) { const row = get(docs, name, a); if (row) { kSeen++; if (row !== K3.map(b => f(a, b)).join("")) { kBad++; } } }
}
step("VALIDATE_KLEENE", kSeen === 0 ? "U" : kBad ? "F" : "T", kSeen === 0 ? "no Kleene table in this msg" : `${kSeen} rows, ${kBad} wrong`);
// 05 VALIDATE_M7: F=00 T=01 U=10, and VALIDATION 0xx1 packs to the stated PACKED
const m7 = { F: get(docs, "M7_ENCODING", "F"), T: get(docs, "M7_ENCODING", "T"), U: get(docs, "M7_ENCODING", "U") };
const m7ok = m7.F === "00" && m7.T === "01" && m7.U === "10";
const packed = get(docs, "VALIDATION", "PACKED");
const pack = (s: string, code: Record<string, string>) => parseInt([...s].map(c => code[c === "0" ? "F" : c === "1" ? "T" : "U"]).join(""), 2).toString(16).toUpperCase().padStart(2, "0");
const m7packed = pack("0xx1", { F: "00", T: "01", U: "10" });
step("VALIDATE_M7", !m7.F ? "U" : m7ok && (!packed || packed === m7packed) ? "T" : "F", `M7 ${m7ok ? "F00 T01 U10" : "differs"}; 0xx1 -> ${m7packed}, msg says ${packed ?? "-"}`);
// 06 VALIDATE_CHNK: U=00 F=10 T=11; a value bound for CHNK must not use 01 (RESERVED)
const ch = { U: get(docs, "CHNK_ENCODING", "U"), F: get(docs, "CHNK_ENCODING", "F"), T: get(docs, "CHNK_ENCODING", "T") };
const chOk = ch.U === "00" && ch.F === "10" && ch.T === "11";
const f2 = get(docs, "FRAME_II", "EXPECTED"), f2t = get(docs, "FRAME_II", "TRANSPORT");
const reservedInChnk = f2 && f2t === "CHNK" ? (f2.match(/.{2}/g) ?? []).filter(p => p === "01").length : 0;
step("VALIDATE_CHNK", !ch.U ? "U" : !chOk || reservedInChnk ? "F" : "T",
  `CHNK ${chOk ? "U00 F10 T11" : "differs"}; FRAME_II (to CHNK) EXPECTED ${f2 ?? "-"} has ${reservedInChnk} RESERVED pairs (01)${reservedInChnk ? ": it is M7 code (0x59 = T T U T), not CHNK code" : ""}`);
// 07 VALIDATE_CRC32: only when the msg states a payload and its CRC
const pay = get(docs, "MSG_SERIALIZATION", "PAYLOAD_HEX"), crc = get(docs, "MSG_SERIALIZATION", "CRC32_HEX");
let crcV: K = "U", crcWhy = "no payload and CRC32 stated";
if (pay && crc) {
  let c = 0xffffffff;
  for (const b of Buffer.from(pay, "hex")) { c ^= b; for (let k = 0; k < 8; k++) { c = c & 1 ? (c >>> 1) ^ 0xedb88320 : c >>> 1; } }
  const got = ((c ^ 0xffffffff) >>> 0).toString(16).toUpperCase().padStart(8, "0");
  crcV = got === crc ? "T" : "F"; crcWhy = `CRC32(${pay}) = ${got}, msg says ${crc}`;
}
step("VALIDATE_CRC32", crcV, crcWhy);
// 08 VALIDATE_P24: 4! orders and 256 x 24 combinations
const p24 = get(docs, "UMTX", "P24"), comb = get(docs, "UMTX", "COMBINATIONS");
step("VALIDATE_P24", !p24 ? "U" : p24 === "24" && (!comb || comb === String(256 * 24)) ? "T" : "F", `P24 ${p24 ?? "-"} (4! = 24), COMBINATIONS ${comb ?? "-"} (256 x 24 = 6144)`);
// 09 COMPARE_IMPLEMENTATIONS: the TS and Rust adapters agree (computed by the runner)
step("COMPARE_IMPLEMENTATIONS", (process.env.COMPARE ?? "U") as K, "TS and Rust modules of branch room, every shared value");
// 0A VALIDATE_RING: ring-check on room, this moment; and the commit the msg reports
const ringC = process.env.RING ?? "";
const ringV: K = ringC === "success" ? "T" : ringC === "failure" ? "F" : "U";
step("VALIDATE_RING", ringV, `ring-check on room: ${ringC || "unknown"}`);
const rep = get(docs, "GITHUB", "REPORTED_COMMIT");
const repV = (process.env.REPORTED ?? "U") as K;
step("REPORTED_COMMIT", repV, `${rep ?? "-"}: ${repV === "T" ? "in this repo" : repV === "F" ? "not in this repo" : "not checked"}`);
// 0B EMIT_BIT: LET = AND of every step; U holds
const LET = and(...out.map(o => o[1]));
step("EMIT_BIT", LET, `LET = ${LET === "T" ? 1 : 0}${LET === "U" ? ", HOLD" : ""}`);

out.forEach(([n, v, why], i) => console.log(`${i.toString(16).toUpperCase().padStart(2, "0")} ${n.padEnd(24)} = ${DSL[v].padEnd(13)} | ${why}`));
console.log(`sha256(msg) = ${createHash("sha256").update(text).digest("hex").slice(0, 16)}`);
process.exitCode = LET === "T" ? 0 : LET === "F" ? 1 : 2;
