// pixel.mts — bytes as pixels: one row per byte, 8 cells, black = 1, MSB on the left. PNG in and out, no libraries.
import { inflateSync, deflateSync, crc32 } from "node:zlib";
import { readFileSync, writeFileSync } from "node:fs";

type Img = { w: number; h: number; ch: number; px: Uint8Array };

export function decodePNG(buf: Buffer): Img {
  if (buf.readUInt32BE(0) !== 0x89504e47) { throw new Error("not a PNG"); }
  let p = 8, w = 0, h = 0, depth = 0, type = 0; const idat: Buffer[] = [];
  while (p < buf.length) {
    const len = buf.readUInt32BE(p), t = buf.toString("ascii", p + 4, p + 8), d = buf.subarray(p + 8, p + 8 + len);
    if (t === "IHDR") { w = d.readUInt32BE(0); h = d.readUInt32BE(4); depth = d[8]; type = d[9]; if (d[12]) { throw new Error("interlaced"); } }
    if (t === "IDAT") { idat.push(d); }
    p += 12 + len;
  }
  if (depth !== 8) { throw new Error("only 8-bit PNG"); }
  const ch = ({ 0: 1, 2: 3, 4: 2, 6: 4 } as Record<number, number>)[type];
  const raw = inflateSync(Buffer.concat(idat)), stride = w * ch, px = new Uint8Array(w * h * ch);
  for (let y = 0; y < h; y++) {
    const f = raw[y * (stride + 1)], row = raw.subarray(y * (stride + 1) + 1, (y + 1) * (stride + 1));
    for (let x = 0; x < stride; x++) {
      const a = x >= ch ? px[y * stride + x - ch] : 0, b = y ? px[(y - 1) * stride + x] : 0, c = x >= ch && y ? px[(y - 1) * stride + x - ch] : 0;
      const pa = Math.abs(b - c), pb = Math.abs(a - c), pc = Math.abs(a + b - 2 * c);
      const pred = [0, a, b, (a + b) >> 1, pa <= pb && pa <= pc ? a : pb <= pc ? b : c][f];
      px[y * stride + x] = (row[x] + pred) & 255;
    }
  }
  return { w, h, ch, px };
}

// transparent pixels count as white paper: blend each pixel over white by its alpha
const lum = (im: Img, x: number, y: number) => {
  const i = (y * im.w + x) * im.ch;
  const v = im.ch >= 3 ? (im.px[i] + im.px[i + 1] + im.px[i + 2]) / 3 : im.px[i];
  const a = im.ch === 4 ? im.px[i + 3] / 255 : im.ch === 2 ? im.px[i + 1] / 255 : 1;
  return v * a + 255 * (1 - a);
};

// find the grid: the box of dark-or-gridline pixels on the left, split into 8 x rows cells, sample cell centres
export function readGrid(im: Img, rows: number): number[] {
  // the grid is the first run of inked columns from the left; it ends at a gap of 10 white columns (the text starts after)
  const ink = (x: number) => { for (let y = 0; y < im.h; y++) { if (lum(im, x, y) < 200) { return true; } } return false; };
  let x0 = 0; while (x0 < im.w && !ink(x0)) { x0++; }
  let x1 = x0, gap = 0;
  for (let x = x0; x < im.w && gap < 10; x++) { if (ink(x)) { x1 = x; gap = 0; } else { gap++; } }
  let y0 = im.h, y1 = 0;
  for (let y = 0; y < im.h; y++) for (let x = x0; x <= x1; x++) if (lum(im, x, y) < 200) { y0 = Math.min(y0, y); y1 = Math.max(y1, y); }
  const cw = (x1 - x0) / 8, chh = (y1 - y0) / rows, out: number[] = [];
  for (let r = 0; r < rows; r++) {
    let byte = 0;
    for (let c = 0; c < 8; c++) {
      const cx = Math.round(x0 + (c + 0.5) * cw), cy = Math.round(y0 + (r + 0.5) * chh);
      byte = (byte << 1) | (lum(im, cx, cy) < 128 ? 1 : 0);
    }
    out.push(byte);
  }
  return out;
}

// write: each bit a cell of `cell` px, black = 1, a 1 px grey grid line
export function encodePNG(bytes: number[], cell = 24): Buffer {
  const w = 8 * cell + 1, h = bytes.length * cell + 1, raw = Buffer.alloc(h * (w + 1));
  for (let y = 0; y < h; y++) {
    raw[y * (w + 1)] = 0;
    for (let x = 0; x < w; x++) {
      const grid = x % cell === 0 || y % cell === 0;
      const r = Math.min(Math.floor(y / cell), bytes.length - 1), c = Math.min(Math.floor(x / cell), 7);
      const on = (bytes[r] >> (7 - c)) & 1;
      raw[y * (w + 1) + 1 + x] = grid ? 160 : on ? 34 : 255;
    }
  }
  const chunk = (t: string, d: Buffer) => { const b = Buffer.alloc(12 + d.length); b.writeUInt32BE(d.length, 0); b.write(t, 4, "ascii"); d.copy(b, 8); b.writeUInt32BE(crc32(Buffer.concat([Buffer.from(t, "ascii"), d])) >>> 0, 8 + d.length); return b; };
  const ihdr = Buffer.alloc(13); ihdr.writeUInt32BE(w, 0); ihdr.writeUInt32BE(h, 4); ihdr[8] = 8; ihdr[9] = 0;
  return Buffer.concat([Buffer.from([0x89, 0x50, 0x4e, 0x47, 0x0d, 0x0a, 0x1a, 0x0a]), chunk("IHDR", ihdr), chunk("IDAT", deflateSync(raw)), chunk("IEND", Buffer.alloc(0))]);
}

const hex = (b: number[]) => b.map(x => x.toString(16).toUpperCase().padStart(2, "0")).join("");
const bits = (b: number[]) => b.map(x => x.toString(2).padStart(8, "0")).join(" ");
const weight = (x: number) => x.toString(2).split("1").length - 1;

// 1. read the user's image
const got = readGrid(decodePNG(readFileSync("in.png")), 8);
console.log("read  :", bits(got));
console.log("hex   :", hex(got), "| msg FRAME_HEX starts 5707E8F805E8F805:", hex(got) === "5707E8F805E8F805" ? "T" : "F");
console.log("weight:", got.map(weight).join(" "), "| 5-of-8 ids:", got.map(x => (weight(x) === 5 ? x.toString(2).padStart(8, "0") : "-")).join(" "));
// 2. write the whole frame (13 bytes: 9 payload + CRC32) and read it back
const frame = [0x57, 0x07, 0xe8, 0xf8, 0x05, 0xe8, 0xf8, 0x05, 0x29, 0x6c, 0x48, 0xea, 0xea];
writeFileSync("frame13.png", encodePNG(frame));
const back = readGrid(decodePNG(readFileSync("frame13.png")), 13);
console.log("frame13 written and read back:", hex(back), hex(back) === hex(frame) ? "T" : "F");
// 3. the bugwire answer in pixels: ל signed line (8C) + LET line to ל: IMPORT is KIT = no (5A)
const ans = [0x8c, 0x5a];
writeFileSync("answer.png", encodePNG(ans));
console.log("answer written and read back:", hex(readGrid(decodePNG(readFileSync("answer.png")), 2)), "(8C = ל, 5A = to ל: IMPORT is KIT)");
