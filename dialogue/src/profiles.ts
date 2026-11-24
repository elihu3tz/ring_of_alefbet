// profiles.ts — the 56 ids (5 of 8), the 8 operations, the 6 output profiles, the 4 arrangements.
import type { Bit } from "./bit.ts";

export const IDS: readonly string[] = Array.from({ length: 256 }, (_, v) => v)
  .filter(v => v.toString(2).split("1").length - 1 === 5)
  .map(v => v.toString(2).padStart(8, "0"));

export const CLAUSES = ["IMPORT IS KIT", "IMPORT IS kit", "IMPORT is KIT", "IMPORT is kit",
  "import IS KIT", "import IS kit", "import is KIT", "import is kit"] as const;

export interface Operation { readonly id: string; readonly opcode: number; readonly action: string; readonly clause: string; readonly VALID: Bit; readonly IS: Bit }
const ACTIONS = ["raw", "concat", "zigo", "reference", "derived", "difference", "AND NOT", "AND"] as const;
export const OPERATIONS: readonly Operation[] = ACTIONS.map((action, opcode) => {
  const a = (opcode >> 2) & 1, b = (opcode >> 1) & 1, c = opcode & 1;
  const VALID = ((1 - a) & b) as Bit;
  return { id: IDS[opcode], opcode, action, clause: CLAUSES[opcode], VALID, IS: (VALID & c) as Bit };
});
export const FEEDBACK_OP = OPERATIONS[7]; // 01010111, import is kit, AND

export function isID(s: string): boolean {
  return /^[01]{8}$/.test(s) && s.split("1").length - 1 === 5;
}
export const indexOfID = (s: string): number => IDS.indexOf(s);

export const OUTPUTS = {
  ib: { code: 0b111000, prefix: "id", suffix: "b" },
  db: { code: 0b111001, prefix: "db", suffix: "" },
  id: { code: 0b111010, prefix: "id", suffix: "" },
  d: { code: 0b111011, prefix: "d", suffix: "" },
  ic: { code: 0b111100, prefix: "id", suffix: "c" },
  dc: { code: 0b111101, prefix: "dc", suffix: "" },
} as const;
export type Output = keyof typeof OUTPUTS;
export const RESERVED = [0b111110, 0b111111] as const;
export const renderID = (id: string, o: Output): string => `${OUTPUTS[o].prefix} ${id}${OUTPUTS[o].suffix}`;

// The 4 arrangements: seven data bits on powers 10^0..10^6, one control bit ("missing") first or last,
// powers ascending or descending. An arrangement is a display order, not an id: it is never passed to isID.
export type Arrangement = 1 | 2 | 3 | 4;
export function arrange(data7: readonly Bit[], control: Bit, n: Arrangement): Bit[] {
  if (data7.length !== 7) { throw new RangeError("seven data bits"); }
  const powers = n === 1 || n === 3 ? [...data7] : [...data7].reverse();
  return n === 1 || n === 2 ? [control, ...powers] : [...powers, control];
}
export function unarrange(bits8: readonly Bit[], n: Arrangement): { data7: Bit[]; control: Bit } {
  const control = n === 1 || n === 2 ? bits8[0] : bits8[7];
  const p = n === 1 || n === 2 ? bits8.slice(1) : bits8.slice(0, 7);
  return { data7: n === 1 || n === 3 ? [...p] : [...p].reverse(), control };
}
