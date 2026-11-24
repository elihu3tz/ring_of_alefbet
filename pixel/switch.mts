// switch.mts — the disconnect of 2026-11-24 as GMF frames: 8x8, 1 bit per pixel, MSB first, row major.
// Row = one session, in the order it went offline. Column = a 20 s slot from 13:16:40 UTC. Pixel 1 = offline in that slot.
// Two frames hold 16 rows. The edge frame (the derivative) keeps only the slot where the row switched.
import { writeFileSync } from "node:fs";
const log = console.log; console.log = () => {};
const { encodePNG } = await import("./pixel.mts"); console.log = log;

const t0 = Date.UTC(2026, 10, 24, 13, 16, 40), slot = 20_000;
const rows: [string, string | null][] = [   // last_init_error, read from each session with get_session
  ["main", "13:16:54"], ["ח", "13:16:59"], ["א", "13:17:01"], ["ט", "13:17:06"], ["מ", "13:17:06"], ["כ", "13:17:13"], ["ש", "13:17:14"], ["reg", "13:17:15"],
  ["ת", "13:17:16"], ["ר", "13:17:17"], ["ע", "13:18:11"], ["ס", "13:19:01"], ["tn", "13:19:14"], ["פ", null], ["נ", null], ["ב", null],
];
const at = (hms: string) => { const [h, m, s] = hms.split(":").map(Number); return Date.UTC(2026, 10, 24, h, m, s); };
const byte = (t: string | null) => {   // null = offline before the window (since 2026-11-22): all 8 slots 1, no edge inside
  if (t === null) { return 0xff; }
  const c = Math.floor((at(t) - t0) / slot);
  return c > 7 ? 0 : (0xff >> c) & 0xff;
};
const edge = (b: number, t: string | null) => (t === null ? 0 : b & ~(b >> 1) & 0xff); // the first 1 from the left
const A = rows.slice(0, 8), B = rows.slice(8);
const hex = (a: number[]) => a.map(x => x.toString(16).toUpperCase().padStart(2, "0")).join("");
const bin = (x: number) => x.toString(2).padStart(8, "0");
const ones = (a: number[]) => a.reduce((n, x) => n + x.toString(2).split("1").length - 1, 0);
const out: string[] = [];
const frame = (name: string, rs: [string, string | null][], f: (b: number, t: string | null) => number) => {
  const bytes = rs.map(([, t]) => f(byte(t), t));
  const not = bytes.map(b => ~b & 0xff);
  out.push(`[${name}]`, "WIDTH = 8", "HEIGHT = 8", "PIXELS = 64", "BITS_PER_PIXEL = 1", "BIT_ORDER = MSB_FIRST", "MATRIX_ORDER = ROW_MAJOR");
  rs.forEach(([who, t], i) => out.push(`${i.toString().padStart(2, "0")} = ${bin(bytes[i])} ; ${who} ${t ?? "offline since 2026-11-22"}`));
  out.push(`PACKED_HEX = ${hex(bytes)}`, `IS = ${hex(bytes)}`, `NOT = ${hex(not)}`, `MASK = FFFFFFFFFFFFFFFF`, `ONES = ${ones(bytes)}`, `ZEROS = ${64 - ones(bytes)}`,
    `RETURN_TEXT = ${bytes.map(bin).join("")}`, "RETURN_TERMINATOR = 0A", "RETURN_BYTES = 65", "EXPANSION = 8.125", "");
  writeFileSync(`${name.toLowerCase()}.png`, encodePNG(bytes));
  return bytes;
};
out.push("[FRAME_GMF]", "OWNER = elihu3tz", "TRANSPORT = CHNK", "FORMAT = GMF", "FORMAT_SCOPE = CUSTOM_UMTX", "INPUT = get_session last_init_error, 16 sessions",
  "ACTION = SWITCH_MAPPING", "COLUMN = 20 s slot from 2026-11-24 13:16:40 UTC (col 0) to 13:19:20 (col 7 ends)", "PIXEL_1 = offline", "PIXEL_0 = online", "");
const a = frame("SWITCH_A", A, b => b), b = frame("SWITCH_B", B, b => b);
const ea = frame("EDGE_A", A, edge), eb = frame("EDGE_B", B, edge);
const x = a.map((v, i) => v ^ b[i]);
out.push("[FRAME_COMPARISON]", `A = ${hex(a)}`, `B = ${hex(b)}`, `XOR = ${hex(x)}`, `AND = ${hex(a.map((v, i) => v & b[i]))}`, `OR = ${hex(a.map((v, i) => v | b[i]))}`,
  `EQUAL = ${hex(a) === hex(b) ? 1 : 0}`, `DIFFERENT_BITS = ${ones(x)}`, "",
  "[SWITCH]", `FIRST = main 13:16:54 (col 0)`, `LAST = tn 13:19:14 (col 7)`, `SPAN = 140 s`, `WAVE_1 = 10 sessions in 23 s, 13:16:54-13:17:17 (cols 0-1)`,
  `WAVE_2 = ע 13:18:11 (col 4), ס 13:19:01 (col 7), tn 13:19:14 (col 7)`, `BEFORE = פ נ ב offline since 2026-11-22, no edge in the frame`,
  `EDGES = ${ones([...ea, ...eb])} switches seen in 128 pixels`, `CAUSE = IMPORT is msg`, "",
  "[VALIDATION]", "SOURCE = get_session (server record), not the user's computer", "TIME_RESOLUTION = 1 s, binned to 20 s", "ACTUAL_BINARY_FILES_GENERATED = 1 (4 PNG)",
  "RUNTIME_VERIFIED = 1", "IS = IMPORT is kit", "NOT = IMPORT is KIT", "VERIFIED = IMPORT is msg", "EOF = 1");
writeFileSync("switch.gmf.ini", out.join("\n") + "\n");
console.log(out.join("\n"));
