// gifchan.mts — a GIF as an opaque channel for a GIFT payload.
//   [EXPORT] FORMAT = GIF, REGISTER = 10, MODE = OPAQUE, RAW_MUTATION = F, AUTO_APPROVAL = F
// The GIF is an 8×8 picture of the sender's frame (1 bit per pixel, ink = #BEBBDE on white).
// The payload rides in an Application Extension ("RINGOPAQ1.0"), which image decoders skip: OPAQUE.
// The [EXPORT] lines ride in a Comment Extension. The payload bytes are copied, never changed: RAW_MUTATION = F.
// encode: node --experimental-strip-types gifchan.mts enc <frame hex> <payload> <out.gif>
// decode: node --experimental-strip-types gifchan.mts dec <in.gif> <out payload>
import { readFileSync, writeFileSync } from "node:fs";
import { createHash } from "node:crypto";

const APP = Buffer.from("RINGOPAQ1.0", "ascii");      // 8-byte identifier + 3-byte auth code
const sha256 = (b: Buffer) => createHash("sha256").update(b).digest("hex");

function subBlocks(data: Buffer): Buffer {
  const parts: Buffer[] = [];
  for (let i = 0; i < data.length; i += 255) {
    const c = data.subarray(i, i + 255);
    parts.push(Buffer.from([c.length]), c);
  }
  parts.push(Buffer.from([0]));
  return Buffer.concat(parts);
}

// LZW for 1-bit pixels with min code size 2: clear = 4, end = 5, codes 3 bits wide.
// A clear code after every two pixels keeps the table from growing, so every code stays 3 bits.
function lzw(pixels: number[]): Buffer {
  const codes: number[] = [];
  for (let i = 0; i < pixels.length; i += 2) { codes.push(4, ...pixels.slice(i, i + 2)); }
  codes.push(5);
  const out: number[] = []; let acc = 0, n = 0;
  for (const c of codes) { acc |= c << n; n += 3; while (n >= 8) { out.push(acc & 0xff); acc >>= 8; n -= 8; } }
  if (n > 0) { out.push(acc & 0xff); }
  return Buffer.from(out);
}

export function encode(frameHex: string, payload: Buffer, exportText: string): Buffer {
  const frame = Buffer.from(frameHex, "hex");
  if (frame.length !== 8) { throw new Error("frame must be 8 bytes"); }
  const pixels: number[] = [];
  for (const row of frame) { for (let b = 7; b >= 0; b--) { pixels.push((row >> b) & 1); } } // MSB first, row major
  return Buffer.concat([
    Buffer.from("GIF89a", "ascii"),
    Buffer.from([8, 0, 8, 0, 0x80, 0, 0]),                       // 8×8, global table of 2 colours
    Buffer.from([0xff, 0xff, 0xff, 0xbe, 0xbb, 0xde]),           // 0 = white, 1 = #BEBBDE
    Buffer.from([0x21, 0xfe]), subBlocks(Buffer.from(exportText, "utf8")),
    Buffer.from([0x21, 0xff, 11]), APP, subBlocks(payload),
    Buffer.from([0x2c, 0, 0, 0, 0, 8, 0, 8, 0, 0]),               // image descriptor
    Buffer.from([2]), subBlocks(lzw(pixels)),
    Buffer.from([0x3b]),
  ]);
}

export function decode(gif: Buffer): { payload: Buffer | null; comment: string } {
  if (gif.subarray(0, 6).toString("ascii") !== "GIF89a") { throw new Error("not GIF89a"); }
  let i = 13 + (gif[10] & 0x80 ? 3 * (2 << (gif[10] & 7)) : 0);
  let payload: Buffer | null = null, comment = "";
  const readBlocks = () => { const p: Buffer[] = []; while (gif[i] !== 0) { p.push(gif.subarray(i + 1, i + 1 + gif[i])); i += gif[i] + 1; } i++; return Buffer.concat(p); };
  while (i < gif.length && gif[i] !== 0x3b) {
    if (gif[i] === 0x21) {
      const label = gif[i + 1]; i += 2;
      if (label === 0xff) { const id = gif.subarray(i + 1, i + 12); i += 12; const d = readBlocks(); if (id.equals(APP)) { payload = d; } }
      else if (label === 0xfe) { comment = readBlocks().toString("utf8"); }
      else { i += gif[i] + 1; readBlocks(); }
    } else if (gif[i] === 0x2c) {
      const packed = gif[i + 9]; i += 10; if (packed & 0x80) { i += 3 * (2 << (packed & 7)); }
      i++; readBlocks();
    } else { throw new Error("bad block at " + i); }
  }
  return { payload, comment };
}

const [cmd, a, b, c] = process.argv.slice(2);
if (cmd === "enc") {
  const payload = readFileSync(b);
  const text = ["[EXPORT]", "#FORMAT = GIF", "#REGISTER = 10", "#MODE = OPAQUE", "#RAW_MUTATION = F", "#AUTO_APPROVAL = F",
    `#PAYLOAD_SHA256 = ${sha256(payload)}`, `#PAYLOAD_BYTES = ${payload.length}`, `#FRAME = ${a}`].join("\n");
  const gif = encode(a, payload, text);
  writeFileSync(c, gif);
  console.log(`gif ${gif.length} B, payload ${payload.length} B sha256 ${sha256(payload).slice(0, 16)}`);
} else if (cmd === "dec") {
  const { payload, comment } = decode(readFileSync(a));
  if (!payload) { console.log("payload: none"); process.exit(2); }
  writeFileSync(b, payload);
  const want = /#PAYLOAD_SHA256 = ([0-9a-f]{64})/.exec(comment)?.[1];
  const ok = want === sha256(payload);
  console.log(`payload ${payload.length} B sha256 ${sha256(payload).slice(0, 16)} matches comment: ${ok ? "T" : "F"}`);
  process.exit(ok ? 0 : 1);
}
