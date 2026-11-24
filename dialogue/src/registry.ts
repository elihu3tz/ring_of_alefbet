// registry.ts — the translated registry: 64 ids of 6 bits (62 assigned, 2 reserved), as the user gave it.
// A registry byte is id(6) then truth(2), truth as in CHNK: U = 00, 01 = reserved, F = 10, T = 11.
// A signed registry line is tel:///<sender 7+1><F8><registry byte>. F8 is address 31 with clause 000;
// addresses stop at 25, so F8 never starts a clause byte and the two kinds of line do not collide.
import { ADDRESS } from "./chnk.ts";

export const REGISTRY = [
  ["RAW", "גולמי"], ["BYTE", "בית"], ["BLOB", "אובייקט תוכן"], ["TREE", "עץ"],
  ["COMMIT", "רשומת גרסה"], ["TAG", "תגית"], ["REF", "הפניה"], ["HEAD", "מצביע נוכחי"],
  ["NOTE", "הערה"], ["INDEX", "אינדקס"], ["WORKTREE", "עץ עבודה"], ["BARE", "מאגר חשוף"],
  ["CONFIG", "תצורה"], ["REFLOG", "יומן הפניות"], ["STASH", "אחסון זמני"], ["PACK", "חבילה"],
  ["HASH", "גיבוב"], ["SIGNATURE", "חתימה"], ["PARENT", "אב"], ["ANCESTOR", "אב קדמון"],
  ["SNAPSHOT", "תמונת מצב"], ["DELTA", "שינוי"], ["DIFF", "הפרש"], ["PATCH", "תיקון"],
  ["MERGE", "מיזוג"], ["REBASE", "שינוי בסיס"], ["FORWARD", "קדימה"], ["BACKWARD", "לאחור"],
  ["RETURN", "החזרה"], ["ROUNDTRIP", "הלוך ושוב"], ["VERIFY", "אימות"], ["FSCK", "בדיקת תקינות"],
  ["REG", "אוגר"], ["CTX_REG", "אוגר הקשר"], ["FRAME", "פריים"], ["REFRAME", "מסגור מחדש"],
  ["ELEMENT", "אלמנט"], ["NESTING", "קינון"], ["HIGHLIGHT", "הדגשה תחבירית"], ["COLOR", "צבע"],
  ["TRUE", "אמת"], ["NOT_TRUE", "אימות ניחוש"], ["PRODUCT", "מכפלה"], ["QUOTIENT", "מנה"],
  ["WEIGHT", "משקל"], ["DERIVATIVE", "נגזרת"], ["NOT_DERIVATIVE", "נגזרת משלימה"], ["NULL", "ערך חסר"],
  ["CLONE", "שכפול"], ["FETCH", "משיכה ללא שילוב"], ["PUSH", "דחיפה"], ["PULL", "משיכה ושילוב"],
  ["BUNDLE", "צרור"], ["ARCHIVE", "ארכיון"], ["TAR", "מעטפת ארכיון"], ["ZIP", "מעטפת דחוסה"],
  ["GIF", "מעטפת תמונה"], ["GIFT", "תבנית שאלות"], ["EXPORT", "ייצוא"], ["IMPORT", "ייבוא"],
  ["RECORDED", "נרשם"], ["EXECUTED", "הורץ"], ["RESERVED", "שמור"], ["RESERVED", "שמור"],
] as const;
export type Frame = (typeof REGISTRY)[number][0];
export const CAPACITY = { TOTAL: 64, ASSIGNED: 62, RESERVED: 2 } as const;
export const REG_MARK = 0xf8;

export type Truth = "T" | "F" | "U";
const T2: Record<Truth, number> = { U: 0b00, F: 0b10, T: 0b11 };
const FROM2: (Truth | null)[] = ["U", null, "F", "T"];

export const idOfFrame = (f: Frame): number => {
  const i = REGISTRY.findIndex(([n]) => n === f);
  if (i < 0 || f === "RESERVED") { throw new SyntaxError("no such frame: " + f); }
  return i;
};
export const hex2 = (b: number) => b.toString(16).toUpperCase().padStart(2, "0");
export const regByte = (f: Frame, t: Truth = "T") => (idOfFrame(f) << 2) | T2[t];
export function readRegByte(b: number) {
  const id = b >> 2, truth = FROM2[b & 3];
  if (b < 0 || b > 0xff || truth === null || REGISTRY[id][0] === "RESERVED") { return null; }
  return { id, hex: hex2(id), frame: REGISTRY[id][0], hebrew: REGISTRY[id][1], truth };
}
// tel:///<sender><F8><id·truth>
export function telReg(from: string, f: Frame, t: Truth = "T"): string {
  const p = ADDRESS.indexOf(from as never) + 1;
  if (p < 1) { throw new SyntaxError("bad sender"); }
  return "tel:///" + [0x80 | p, REG_MARK, regByte(f, t)].map(hex2).join("");
}
export function readTelReg(line: string) {
  const m = /^tel:\/\/\/([0-9A-F]{2})F8([0-9A-F]{2})$/i.exec(line);
  if (!m) { return null; }
  const s = parseInt(m[1], 16), r = readRegByte(parseInt(m[2], 16));
  if (!(s & 0x80) || (s & 0x7f) < 1 || (s & 0x7f) > 26 || !r) { return null; }
  return { from: ADDRESS[(s & 0x7f) - 1], ...r };
}
// a run of frames as bits: 8 bits per frame, the same 0/1 channel as the other lines
export const regBits = (fs: [Frame, Truth][]) => fs.map(([f, t]) => regByte(f, t).toString(2).padStart(8, "0")).join(" ");
