// not.ts — NOT built on everything above. Each NOT is its own inverse: NOT(NOT(x)) = x.
import { type Bit, type Truth, type Key, NOT as notBit, XOR, AND } from "./bit.ts";
import { CLAUSES, isID } from "./profiles.ts";

export const notBits = (bits: readonly Bit[]): Bit[] => bits.map(notBit);
export const notKey = (k: Key, value: number): number => (value ^ k.MASK) >>> 0;                    // IS -> NOT, NOT -> IS
export const notTruth = (t: Truth): Truth => (t === "T" ? "F" : t === "F" ? "T" : "U");          // U has no NOT, it stays U
export const notClause = (opcode: number): number => opcode ^ 0b001;                              // flips the third word: kit <-> KIT
export const notClauseText = (c: string): string => CLAUSES[notClause(CLAUSES.indexOf(c as never))];
// NOT of an id is its 3-of-8 shadow: never an id, so a NOT-ed id is told apart from an id at once.
export const notID = (id: string): string => [...id].map(c => (c === "1" ? "0" : "1")).join("");
export const isNotID = (s: string): boolean => /^[01]{8}$/.test(s) && !isID(s) && isID(notID(s));
export const notStatus = (status: number): number => status ^ 0x8000;                            // passed <-> did not pass
export const notByte = (b: number): number => (~b) & 0xff;
export const notBytes = (u: Uint8Array): Uint8Array => u.map(notByte);
export const notChannel = (s: string): string => s.replace(/[01]/g, c => (c === "1" ? "0" : "1"));
// NOT on the half adder: XNOR message, NAND feedback.
export const XNOR = (a: Bit, b: Bit): Bit => notBit(XOR(a, b));
export const NAND = (a: Bit, b: Bit): Bit => notBit(AND(a, b));
