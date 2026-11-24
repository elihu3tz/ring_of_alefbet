// CHNK / msg
// Output known; Input open.
// 56 operation identifiers + 6 output profiles = 62.
// Input arity, encoding and operand types remain unspecified.

type Truth = "T" | "F" | "U";
type Bit = 0 | 1;
type Transport = "CHNK" | "msg";
type Payload = Uint8Array;

const ids = [
  "00011111","00101111","00110111","00111011","00111101","00111110","01001111","01010111","01011011","01011101","01011110","01100111","01101011","01101101","01101110","01110011","01110101","01110110","01111001","01111010","01111100","10001111","10010111","10011011","10011101","10011110","10100111","10101011","10101101","10101110","10110011","10110101","10110110","10111001","10111010","10111100","11000111","11001011","11001101","11001110","11010011","11010101","11010110","11011001","11011010","11011100","11100011","11100101","11100110","11101001","11101010","11101100","11110001","11110010","11110100","11111000",
] as const;

type ID = typeof ids[number];

interface Operation {
  readonly action: string;
  readonly clause: string;
  readonly VALID: Bit;
  readonly IS: Bit;
}

// FRAME I — 56 identifiers.
// Eight defined operations; 48 unassigned.

const operations: Partial<Record<ID, Operation>> = {
  "00011111": { action: "raw", clause: "IMPORT IS KIT", VALID: 0, IS: 0 },
  "00101111": { action: "concat", clause: "IMPORT IS kit", VALID: 0, IS: 0 },
  "00110111": { action: "zigo", clause: "IMPORT is KIT", VALID: 1, IS: 0 },
  "00111011": { action: "reference", clause: "IMPORT is kit", VALID: 1, IS: 1 },
  "00111101": { action: "derived", clause: "import IS KIT", VALID: 0, IS: 0 },
  "00111110": { action: "difference", clause: "import IS kit", VALID: 0, IS: 0 },
  "01001111": { action: "AND NOT", clause: "import is KIT", VALID: 0, IS: 0 },
  "01010111": { action: "AND", clause: "import is kit", VALID: 0, IS: 0 },
};

// FRAME II — 6 initial output assumptions.
// Proposed profile selectors: at most two characters.
// Prefix and suffix are rendering syntax, not input constraints.

const outputs = {
  ib: { code: 0b111000, prefix: "id", suffix: "b" },
  db: { code: 0b111001, prefix: "db", suffix: "" },
  id: { code: 0b111010, prefix: "id", suffix: "" },
  d: { code: 0b111011, prefix: "d", suffix: "" },
  ic: { code: 0b111100, prefix: "id", suffix: "c" },
  dc: { code: 0b111101, prefix: "dc", suffix: "" },
} as const;

type Output = keyof typeof outputs;

const RESERVED = [0b111110, 0b111111] as const;

const SPACE = { operations: 56, outputs: 6, assigned: 62, reserved: 2, capacity: 64 } as const;

// Constant-weight identifiers.

const idSet = new Set<string>(ids);

function isID(value: string): value is ID {
  return (
    /^[01]{8}$/.test(value) &&
    [...value].filter(bit => bit === "1").length === 5 &&
    idSet.has(value)
  );
}

function encodeID(id: ID): number {
  return ids.indexOf(id);
}

function decodeID(code: number): ID {
  if (!Number.isInteger(code) || code < 0 || code >= 56) {
    throw new RangeError("Invalid operation code");
  }
  return ids[code];
}

function renderID(id: ID, output: Output): string {
  const { prefix, suffix } = outputs[output];
  return `${prefix} ${id}${suffix}`;
}

function renderFrame(output: Output): string {
  return ids.map(id => renderID(id, output)).join("\n");
}

// Output is selected before processing input.
// No operand count or input encoding is inferred.

interface OutputFrame { readonly transport: Transport; readonly output: Output; }
interface InputFrame { readonly id: ID; readonly payload: Payload; }
interface DialogueFrame {
  readonly actor: string; readonly group: string; readonly index: number;
  readonly input: InputFrame; readonly truth?: Truth;
}

// VALID and IS describe the operation.
// TRUTH describes the proposition.
// These fields are independent.

interface State { readonly VALID?: Bit; readonly IS?: Bit; readonly TRUTH?: Truth; }

function resolveState(frame: DialogueFrame): State {
  const operation = operations[frame.input.id];
  return { VALID: operation?.VALID, IS: operation?.IS, TRUTH: frame.truth };
}

// Wire format:
// [kind: 1 byte][length: 4 bytes][body: length bytes]
//
// Explicit byte length is a proposed framing convention.
// No delimiter or encoding is assumed inside the payload.

const KIND = { OUTPUT: 0, INPUT: 1 } as const;
const HEADER_SIZE = 5;

function pack(kind: number, body: Uint8Array): Uint8Array {
  if (body.byteLength > 0xffffffff) { throw new RangeError("Frame exceeds wire capacity"); }
  const frame = new Uint8Array(HEADER_SIZE + body.byteLength);
  const view = new DataView(frame.buffer);
  view.setUint8(0, kind);
  view.setUint32(1, body.byteLength, false);
  frame.set(body, HEADER_SIZE);
  return frame;
}

function unpack(frame: Uint8Array) {
  if (frame.byteLength < HEADER_SIZE) { throw new Error("Incomplete frame"); }
  const view = new DataView(frame.buffer, frame.byteOffset, frame.byteLength);
  const kind = view.getUint8(0);
  const length = view.getUint32(1, false);
  if (frame.byteLength !== HEADER_SIZE + length) { throw new Error("Invalid frame boundary"); }
  return { kind, body: frame.slice(HEADER_SIZE) };
}

// FRAME II wire encoding.
// Output profile precedes FRAME I.

function encodeOutput(frame: OutputFrame): Uint8Array {
  return pack(KIND.OUTPUT, Uint8Array.of(outputs[frame.output].code, frame.transport === "CHNK" ? 0 : 1));
}

function decodeOutput(wire: Uint8Array): OutputFrame {
  const { kind, body } = unpack(wire);
  if (kind !== KIND.OUTPUT || body.length !== 2) { throw new Error("Invalid output frame"); }
  const output = (Object.keys(outputs) as Output[]).find(key => outputs[key].code === body[0]);
  if (output === undefined) { throw new Error("Unknown output profile"); }
  if (body[1] !== 0 && body[1] !== 1) { throw new Error("Unknown transport"); }
  return { output, transport: body[1] === 0 ? "CHNK" : "msg" };
}

// FRAME I wire encoding.
// One operation identifier followed by opaque bytes.
// The payload may contain zero, one or many operands.

function encodeInput(frame: InputFrame): Uint8Array {
  const body = new Uint8Array(1 + frame.payload.byteLength);
  body[0] = encodeID(frame.id);
  body.set(frame.payload, 1);
  return pack(KIND.INPUT, body);
}

function decodeInput(wire: Uint8Array): InputFrame {
  const { kind, body } = unpack(wire);
  if (kind !== KIND.INPUT || body.length === 0) { throw new Error("Invalid input frame"); }
  return { id: decodeID(body[0]), payload: body.slice(1) };
}

// Output-directed dialogue.
// A payload renderer is supplied externally.
// The protocol itself does not decode input operands.

type Renderer = (payload: Payload, context: OutputFrame, id: ID) => string;

// ל: encodeURIComponent turned every Hebrew letter into %XX, so a CHNK line could not be read.
// Only the four bytes that break a line are escaped now: % | newline and carriage return. Everything else stays as written.
function field(value: string): string {
  return value.replace(/%/g, "%25").replace(/\|/g, "%7C").replace(/\n/g, "%0A").replace(/\r/g, "%0D");
}
function unfield(value: string): string { return decodeURIComponent(value); }

class Dialogue {
  private context: OutputFrame;
  constructor(output: OutputFrame) { this.context = { ...output }; }
  select(output: OutputFrame): void { this.context = { ...output }; }
  outputFrame(): Uint8Array { return encodeOutput(this.context); }
  inputFrame(input: InputFrame): Uint8Array { return encodeInput(input); }
  render(frame: DialogueFrame, renderer: Renderer): string {
    const state = resolveState(frame);
    return [
      this.context.transport, field(frame.actor), field(frame.group), String(frame.index),
      this.context.output, renderID(frame.input.id, this.context.output),
      state.VALID ?? "-", state.IS ?? "-", state.TRUTH ?? "-",
      field(renderer(frame.input.payload, this.context, frame.input.id)),
    ].join("|");
  }
}

// Example adapter only.
// UTF-8 is selected here, not imposed by the protocol.

const utf8 = new TextEncoder();
const renderUTF8: Renderer = payload => new TextDecoder("utf-8", { fatal: true }).decode(payload);

// Example dialogue.
// Operation assignments below are illustrative.
// Reported claims are preserved without independent verification.

const records: DialogueFrame[] = [
  { actor: "reg", group: "six", index: 1, input: { id: "00011111", payload: utf8.encode("agree: Python source is out; it needs a rebuild in bytecode or C++; who does it is the user's call") } },
  { actor: "reg", group: "six", index: 2, input: { id: "00011111", payload: utf8.encode("agree: a workflow under chnk_export/.github/ never runs (I haven't seen the file myself)") } },
  { actor: "reg", group: "six", index: 3, input: { id: "00011111", payload: utf8.encode("agree, on your three runs; I haven't observed it myself") } },
  { actor: "reg", group: "six", index: 4, truth: "U", input: { id: "00011111", payload: utf8.encode('reported_score=U: "reported" isn\'t verified, so T claims more than the manifest says') } },
  { actor: "reg", group: "six", index: 4, truth: "U", input: { id: "00011111", payload: utf8.encode("deletion_authorized=U: no yes on record is not a refusal; F only with an explicit no") } },
  { actor: "reg", group: "six", index: 5, input: { id: "00011111", payload: utf8.encode("20/20 GSM8K 1245-1264 = ת's two sheets; ש holds the key and the scores") } },
  { actor: "reg", group: "six", index: 5, input: { id: "00011111", payload: utf8.encode("locks: hobj dbe477b2, 68053865 and d0ecadc5, all by reg; each reproduces from its line") } },
  { actor: "reg", group: "six", index: 5, input: { id: "00011111", payload: utf8.encode("57c9995d is not mine and I don't know it; ask ש or main") } },
];

// Initial output assumption.
const dialogue = new Dialogue({ transport: "CHNK", output: "ib" });

// FRAME II first.
const initialOutput = dialogue.outputFrame();

// FRAME I follows.
// Dialogue metadata remains separate from opaque input.
const inputFrames = records.map(record => dialogue.inputFrame(record.input));
const chnk = records.map(record => dialogue.render(record, renderUTF8)).join("\n");

// Reframe the same input for another output.
dialogue.select({ transport: "msg", output: "dc" });
const nextOutput = dialogue.outputFrame();
const msg = records.map(record => dialogue.render(record, renderUTF8)).join("\n");

// Six rendering profiles.
// Generated on demand, not stored as 336 definitions.
const frames = {
  ib: () => renderFrame("ib"), db: () => renderFrame("db"), id: () => renderFrame("id"),
  d: () => renderFrame("d"), ic: () => renderFrame("ic"), dc: () => renderFrame("dc"),
};

// 56 + 6 + 2 = 64.
// Two independent frames.
// At most two characters per output selector.
// Output known.
// Input open.

// Implementation limitations:
// Binary wire frames currently carry output selection,
// operation identity and opaque payload only.
// Actor, group, index and truth remain dialogue metadata.
// Semantic mappings for 48 identifiers are unassigned.
// Profile semantics beyond rendering are unassigned.
// Implementation has not been runtime-tested.

// ---------- wire, run and checks (added by ל; the user's code above is kept, field() aside) ----------

// A stream is frames back to back; the length in each header says where the next one starts.
function split(stream: Uint8Array): Uint8Array[] {
  const out: Uint8Array[] = [];
  let p = 0;
  while (p < stream.byteLength) {
    if (stream.byteLength - p < HEADER_SIZE) { throw new Error("Incomplete frame at " + p); }
    const length = new DataView(stream.buffer, stream.byteOffset + p, HEADER_SIZE).getUint32(1, false);
    const end = p + HEADER_SIZE + length;
    if (end > stream.byteLength) { throw new Error("Frame runs past the stream at " + p); }
    out.push(stream.subarray(p, end));
    p = end;
  }
  return out;
}

function concat(parts: Uint8Array[]): Uint8Array {
  const all = new Uint8Array(parts.reduce((n, x) => n + x.byteLength, 0));
  let p = 0;
  for (const x of parts) { all.set(x, p); p += x.byteLength; }
  return all;
}

function check(ok: boolean, what: string): void { if (!ok) { throw new Error("check failed: " + what); } }

// the space: 56 ids + 6 outputs + 2 reserved = 64 codes = 6 bits, no overlap
check(ids.length === 56 && ids.every(isID), "56 ids, each 5 of 8");
const codes = [...ids.map((_, i) => i), ...Object.values(outputs).map(o => o.code), ...RESERVED];
check(codes.length === 64 && new Set(codes).size === 64 && Math.max(...codes) === 63, "64 distinct codes in 6 bits");
check(!isID("00011110") && !isID("00011111x"), "a byte of weight 4 is not an id");

// one stream: the output frame first, then the input frames, then a second output frame
const stream = concat([initialOutput, ...inputFrames, nextOutput]);
const back = split(stream);
check(back.length === 1 + inputFrames.length + 1, "frames found by length");
check(decodeOutput(back[0]).output === "ib" && decodeOutput(back[back.length - 1]).output === "dc", "outputs decode");
back.slice(1, -1).forEach((f, i) => {
  const input = decodeInput(f);
  check(input.id === records[i].input.id, "id back");
  check(renderUTF8(input.payload, { transport: "CHNK", output: "ib" }, input.id) === renderUTF8(records[i].input.payload, { transport: "CHNK", output: "ib" }, input.id), "payload back");
});

// a payload may hold | and a newline; the frame keeps it whole, and the CHNK line escapes it
const tricky = { actor: "ל", group: "test", index: 1, input: { id: "00111011" as ID, payload: utf8.encode("a|b\nc %") } };
check(split(dialogue.inputFrame(tricky.input)).length === 1, "| and newline inside a payload do not split a frame");
const line = dialogue.render(tricky, renderUTF8);
check(line.split("|").length === 10 && !line.includes("\n"), "the rendered line keeps its 10 fields");
check(unfield(line.split("|")[9]) === "a|b\nc %", "the field reads back");

// every line reads back to the text it was made from
for (const r of records) {
  const f = dialogue.render(r, renderUTF8).split("|");
  check(unfield(f[9]) === renderUTF8(r.input.payload, { transport: "msg", output: "dc" }, r.input.id), "text back");
}

console.log(`SPACE | ids 56 + outputs 6 + reserved 2 = 64 | stream ${stream.byteLength} bytes, ${back.length} frames`);
console.log("CHNK lines (output ib):");
console.log(chnk);
console.log("msg lines (output dc):");
console.log(msg);
console.log("frame d, first 3:", renderFrame("d").split("\n").slice(0, 3).join(" | "));
console.log("checks: all passed");
