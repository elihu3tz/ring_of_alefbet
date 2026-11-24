// [RADIX / SYMBOL.REG] — 6-bit one-hot symbol register, MASK 3F; dots drawn LSB first (left), 1 = BEBBDE, 0 = 414421.

export const MASK = 0x3f;
export const WIDTH = 6;
export const SYMBOL = {
  NODE: 0b000001,   // ●  session row
  BRIDGE: 0b000010, // 🖥̸ runs on the computer, computer unreachable
  CLOUD: 0b000100,  // ☁  runs in the cloud
  GIT: 0b001000,    // ⎇  branch with changes
  NEW: 0b010000,    // ●  unread
  ERROR: 0b100000,  // ⚠  last turn failed
} as const;
export type Symbol = keyof typeof SYMBOL;
export const COLOR = { 1: "#BEBBDE", 0: "#414421" } as const;

// three-state register: value + validity (x = unknown, never read as 0)
export type Reg3 = { value: number; valid: number };
export const reg = (...on: Symbol[]): Reg3 => ({ value: on.reduce((a, s) => a | SYMBOL[s], 0), valid: MASK });
export const unknown = (r: Reg3, ...s: Symbol[]): Reg3 => ({ value: r.value & ~s.reduce((a, k) => a | SYMBOL[k], 0), valid: r.valid & ~s.reduce((a, k) => a | SYMBOL[k], 0) });

export const bits = (r: Reg3): string =>
  [...Array(WIDTH)].map((_, i) => WIDTH - 1 - i).map(b => (r.valid >> b & 1 ? String(r.value >> b & 1) : "x")).join("");
export const dots = (r: Reg3): string[] =>
  [...Array(WIDTH)].map((_, b) => (r.valid >> b & 1 ? COLOR[(r.value >> b & 1) as 0 | 1] : "x"));
export const hex = (n: number) => n.toString(16).toUpperCase().padStart(2, "0");

// NOT(...) = complement inside the mask; unknown stays unknown
export const NOT = (r: Reg3): Reg3 => ({ value: ~r.value & r.valid & MASK, valid: r.valid });
// printf only msb: the highest set bit, or 0
export const msb = (r: Reg3): number => { const v = r.value & r.valid; return v ? 1 << (31 - Math.clz32(v)) : 0; };
export const names = (n: number): Symbol[] => (Object.keys(SYMBOL) as Symbol[]).filter(s => n & SYMBOL[s]);

// ── wording → on / off ───────────────────────────────────────────────────────
export const MODE = {
  PROSE: 1 << 0,       // code only           → off
  PROCESS: 1 << 1,     // export raw          → off  (RAW_MUTATION = F)
  ORDER_FIRST: 1 << 2, // export first        → on
  NARROW: 1 << 3,      // printf only msb     → on
  INTERPRET: 1 << 4,   // ignore any interpretation → off (undefined stays U)
  OUTSIDE: 1 << 5,     // [ONLY]              → off  (only fields inside the block)
} as const;
export type Mode = { on: number; flags: Record<string, "T" | "F" | "U"> };
export const DEFAULT: Mode = { on: MODE.PROSE | MODE.PROCESS | MODE.INTERPRET | MODE.OUTSIDE, flags: {} };

export function command(m: Mode, line: string): Mode {
  const t = line.trim(), on = m.on, flags = { ...m.flags };
  if (/^code only$|^typescript only$/i.test(t)) { return { on: on & ~MODE.PROSE, flags }; }
  if (/^export raw$/i.test(t)) { return { on: on & ~MODE.PROCESS, flags: { ...flags, RAW_MUTATION: "F" } }; }
  if (/^export first$/i.test(t)) { return { on: on | MODE.ORDER_FIRST, flags }; }
  if (/^printf only msb$/i.test(t)) { return { on: on | MODE.NARROW, flags }; }
  if (/^ignore any interpretation$/i.test(t)) { return { on: on & ~MODE.INTERPRET, flags }; }
  if (/^\[ONLY\]$/.test(t)) { return { on: on & ~MODE.OUTSIDE, flags }; }
  const f = /^#(\w+)\s*=\s*(T|F|U|msg)$/.exec(t);
  if (f) { return { on, flags: { ...flags, [f[1]]: f[2] === "msg" ? "U" : (f[2] as "T" | "F" | "U") } }; }
  return m; // not a command: no change, no guess
}

// ── the rows of the session list (screenshot 18:37) ──────────────────────────
export const ROWS: [string, Reg3][] = [
  ["An · node · letter 8", reg("NODE", "BRIDGE")],
  ["Aב · letter 2", reg("NODE", "BRIDGE")],
  ["Aא · reg · seed 01", reg("NODE", "BRIDGE")],
  ["Aל · node · letter 30", reg("NODE", "CLOUD", "NEW")],
  ["חיבור רגיסטר לפרוייקט", reg("NODE", "BRIDGE")],
  ["Hebrew gematria analyzer NASM", reg("GIT", "CLOUD")],
  ["report · message only (shin.git) ש", reg("NODE", "BRIDGE")],
  ["בניית מחשב מאפס", reg("ERROR", "BRIDGE")],
  ["ערוץ הודעות: משתמש ← ש (seed)", reg("NODE", "BRIDGE")],
];

// ── checks ───────────────────────────────────────────────────────────────────
const ok = (c: boolean, w: string) => { if (!c) { throw new Error("FAIL " + w); } };
(Object.keys(SYMBOL) as Symbol[]).forEach((s, i) => {
  const r = reg(s);
  ok(bits(r) === (1 << i).toString(2).padStart(6, "0"), "one-hot " + s);
  ok(dots(r)[i] === COLOR[1] && dots(r).filter(c => c === COLOR[1]).length === 1, "dot " + s);
});
ok(Object.values(SYMBOL).reduce((a, b) => a | b, 0) === MASK && hex(MASK) === "3F", "MASK 3F");
ok(bits(NOT(reg("NODE", "CLOUD", "NEW"))) === "101010", "NOT");
ok(bits(NOT(unknown(reg("NODE"), "NEW"))) === "1x1110", "NOT keeps x");
ok(names(msb(reg("ERROR", "BRIDGE")))[0] === "ERROR", "msb");
let m = DEFAULT;
for (const c of ["typescript only", "export raw", "export first", "printf only msb", "ignore any interpretation", "[ONLY]", "#AUTO_APPROVAL = F", "#VERIFIED = msg"]) { m = command(m, c); }
ok(m.on === (MODE.ORDER_FIRST | MODE.NARROW) && m.flags.AUTO_APPROVAL === "F" && m.flags.VERIFIED === "U" && m.flags.RAW_MUTATION === "F", "commands");

for (const [name, r] of ROWS) {
  console.log(`${hex(r.value)} ${bits(r)} ${names(r.value).join("|").padEnd(15)} msb=${names(msb(r))[0].padEnd(6)} NOT=${bits(NOT(r))}  ${name}`);
}
console.log(`MODE ${m.on.toString(2).padStart(6, "0")} ${JSON.stringify(m.flags)}`);
