// bit.ts — the one-bit channel, the keys, and the two-bit truth.
export type Bit = 0 | 1;
export type Truth = "T" | "F" | "U";

export const NOT = (b: Bit): Bit => (b ^ 1) as Bit;
export const AND = (a: Bit, b: Bit): Bit => (a & b) as Bit;
export const XOR = (a: Bit, b: Bit): Bit => (a ^ b) as Bit;

// Keys: IS xor MASK = NOT, NOT xor MASK = IS, IS and NOT = 0, IS or NOT = MASK, at every width.
export interface Key { readonly name: string; readonly width: number; readonly IS: number; readonly NOT: number; readonly MASK: number }
const key = (name: string, width: number, IS: number): Key => {
  const MASK = width >= 31 ? 0xffffffff : (1 << width) - 1;
  return { name, width, IS, NOT: (IS ^ MASK) >>> 0, MASK };
};
export const KEYS = {
  CHANNEL1: key("CHANNEL1", 1, 0b1),
  OPCODE3: key("OPCODE3", 3, 0b111),
  KEY5: key("KEY5", 5, 0b11101),
  CODE6: key("CODE6", 6, 0b111111),
  OPID8: key("OPID8", 8, 0b01010111),
  BYTE8: key("BYTE8", 8, 0xba),
  STATUS15: key("STATUS15", 15, 0x7ffe),
} as const;
export function keyHolds(k: Key): boolean {
  return (k.IS ^ k.MASK) === k.NOT && (k.NOT ^ k.MASK) === k.IS && (k.IS & k.NOT) === 0 && ((k.IS | k.NOT) >>> 0) === k.MASK;
}

// Truth in two bits: VALID then IS. 00 = U, 01 = RESERVED, 10 = F, 11 = T.
// This carries TRUTH; it does not change VALID and IS of an operation.
export function encodeTruth(t: Truth): [Bit, Bit] {
  return t === "U" ? [0, 0] : t === "F" ? [1, 0] : [1, 1];
}
export function decodeTruth(valid: Bit, is: Bit): Truth {
  if (valid === 0) {
    if (is === 1) { throw new Error("RESERVED"); }
    return "U";
  }
  return is === 1 ? "T" : "F";
}

// The channel sends only "0" and "1".
export function toChannel(bits: readonly Bit[]): string { return bits.join(""); }
export function fromChannel(s: string): Bit[] {
  if (!/^[01]*$/.test(s)) { throw new SyntaxError("the channel carries only 0 and 1"); }
  return [...s].map(c => (c === "1" ? 1 : 0) as Bit);
}

// Half adder: the message is the sum bit (XOR), the feedback is the carry bit (AND).
export function dialogue(a: Bit, b: Bit) {
  const MESSAGE = XOR(a, b);
  const FEEDBACK = AND(a, b);
  return { MESSAGE, FEEDBACK, IS: MESSAGE, NOT: NOT(MESSAGE), MASK: 1 as Bit, SUM: MESSAGE + 2 * FEEDBACK };
}

// Feedback of two checks (import is kit, AND). An unknown check stays U, it never becomes 0.
export function feedback(inbox: Truth, ring: Truth): Truth {
  if (inbox === "F" || ring === "F") { return "F"; }
  if (inbox === "U" || ring === "U") { return "U"; }
  return "T";
}

// Status word, 16 bits: bit 15 = did not pass; bits 14..0 the line.
export const passed = (status: number): boolean => (status & 0x8000) === 0;
export const withStatus = (line15: number, ok: boolean): number => (ok ? 0 : 0x8000) | (line15 & KEYS.STATUS15.MASK);
