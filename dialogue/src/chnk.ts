// chnk.ts — CHNK lines, tel:/// signed lines (7+1 sender), frames (kind, length, body), and the one-bit channel.
import { type Bit, toChannel, fromChannel } from "./bit.ts";
import { IDS, OUTPUTS, type Output, indexOfID } from "./profiles.ts";

export const ADDRESS = [..."אבגדהוזחטיכלמנסעפצקרשת", "main", "tmp", "n", "tn"] as const;
export const CLAUSE_WORD = ["not held", "held", "no", "yes", "release", "hold", "stop", "wake"] as const;

// CHNK line: only % | newline and CR are escaped, so the text stays readable.
const esc = (v: string) => v.replace(/%/g, "%25").replace(/\|/g, "%7C").replace(/\n/g, "%0A").replace(/\r/g, "%0D");
export function chnk(from: string, kind: string, topic: string, text: string): string {
  return ["CHNK", from, kind, topic, text].map((f, i) => (i === 0 ? f : esc(f))).join("|");
}
export function parseChnk(line: string) {
  const f = line.split("|");
  if (f[0] !== "CHNK" || f.length < 5 || line.includes("\n")) { throw new SyntaxError("not a CHNK line"); }
  const [, from, kind, topic, ...rest] = f.map(decodeURIComponent);
  return { from, kind, topic, text: rest.join("|") };
}

// tel:/// signed line: sender in 7+1 (C = 1, place 1..26), then 5 bits address + 3 bits clause.
export function telFrom(from: string, to: string, clause: number): string {
  const p = ADDRESS.indexOf(from as never) + 1, a = ADDRESS.indexOf(to as never);
  if (p < 1 || a < 0 || clause < 0 || clause > 7) { throw new SyntaxError("bad tel line"); }
  return "tel:///" + [0x80 | p, (a << 3) | clause].map(b => b.toString(16).toUpperCase().padStart(2, "0")).join("");
}
export function readTel(line: string) {
  const m = /^tel:\/\/\/([0-9A-F]{2})([0-9A-F]{2})$/i.exec(line);
  if (!m) { return null; }
  const s = parseInt(m[1], 16), b = parseInt(m[2], 16);
  if (!(s & 0x80) || (s & 0x7f) < 1 || (s & 0x7f) > 26 || b >> 3 > 25) { return null; }
  return { from: ADDRESS[(s & 0x7f) - 1], to: ADDRESS[b >> 3], clause: b & 7, word: CLAUSE_WORD[b & 7] };
}

// Frame: [kind 1 byte][length 4 bytes, big endian][body]. A stream is frames back to back.
export const KIND = { OUTPUT: 0, INPUT: 1 } as const;
export function pack(kind: number, body: Uint8Array): Uint8Array {
  const f = new Uint8Array(5 + body.byteLength);
  const v = new DataView(f.buffer);
  v.setUint8(0, kind);
  v.setUint32(1, body.byteLength, false);
  f.set(body, 5);
  return f;
}
export function split(stream: Uint8Array): { kind: number; body: Uint8Array }[] {
  const out: { kind: number; body: Uint8Array }[] = [];
  for (let p = 0; p < stream.byteLength;) {
    if (stream.byteLength - p < 5) { throw new Error("incomplete frame"); }
    const v = new DataView(stream.buffer, stream.byteOffset + p, 5);
    const end = p + 5 + v.getUint32(1, false);
    if (end > stream.byteLength) { throw new Error("frame runs past the stream"); }
    out.push({ kind: v.getUint8(0), body: stream.slice(p + 5, end) });
    p = end;
  }
  return out;
}
export const outputFrame = (o: Output, transport: "CHNK" | "msg") =>
  pack(KIND.OUTPUT, Uint8Array.of(OUTPUTS[o].code, transport === "CHNK" ? 0 : 1));
export function inputFrame(id: string, payload: Uint8Array): Uint8Array {
  const i = indexOfID(id);
  if (i < 0) { throw new RangeError("not an id"); }
  const body = new Uint8Array(1 + payload.byteLength);
  body[0] = i;
  body.set(payload, 1);
  return pack(KIND.INPUT, body);
}
export const idOf = (body: Uint8Array): string => IDS[body[0]];

// Frames as a 0/1 channel and back: every byte as 8 bits, MSB first.
export function framesToChannel(stream: Uint8Array): string {
  const bits: Bit[] = [];
  for (const b of stream) { for (let k = 7; k >= 0; k--) { bits.push(((b >> k) & 1) as Bit); } }
  return toChannel(bits);
}
export function channelToFrames(s: string): Uint8Array {
  const bits = fromChannel(s);
  if (bits.length % 8) { throw new Error("the channel is not whole bytes"); }
  const out = new Uint8Array(bits.length / 8);
  bits.forEach((b, i) => { out[i >> 3] |= b << (7 - (i & 7)); });
  return out;
}
