import { type Bit, KEYS, keyHolds, encodeTruth, decodeTruth, toChannel, fromChannel, dialogue, feedback, withStatus, passed } from "../src/bit.ts";
import { IDS, OPERATIONS, FEEDBACK_OP, isID, OUTPUTS, RESERVED, renderID, arrange, unarrange } from "../src/profiles.ts";
import { chnk, parseChnk, telFrom, readTel, outputFrame, inputFrame, split, idOf, framesToChannel, channelToFrames, KIND } from "../src/chnk.ts";
import { holdByParents, ringFeedback, checkTruth } from "../src/ring.ts";
import * as N from "../src/not.ts";
import * as R from "../src/registry.ts";
import { zctx } from "../src/zctx.ts";

let n = 0;
const ok = (c: boolean, what: string) => { n++; if (!c) { throw new Error("FAIL " + what); } };
const B = (s: string) => [...s].map(c => +c as Bit);

// keys
for (const k of Object.values(KEYS)) { ok(keyHolds(k), "key " + k.name); ok(N.notKey(k, N.notKey(k, k.IS)) === k.IS && N.notKey(k, k.IS) === k.NOT, "NOT key " + k.name); }
ok(KEYS.STATUS15.NOT === 0x0001 && KEYS.BYTE8.NOT === 0x45 && KEYS.KEY5.NOT === 0b00010 && KEYS.OPID8.NOT === 0b10101000, "key values of the plan");
// truth
for (const t of ["T", "F", "U"] as const) { const [v, i] = encodeTruth(t); ok(decodeTruth(v, i) === t, "truth " + t); ok(N.notTruth(N.notTruth(t)) === t, "NOT truth " + t); }
let threw = false; try { decodeTruth(0, 1); } catch { threw = true; } ok(threw, "01 is RESERVED");
ok(N.notTruth("U") === "U", "U has no NOT");
// half adder and its NOT
for (const [a, b] of [[0, 0], [0, 1], [1, 0], [1, 1]] as [Bit, Bit][]) {
  const d = dialogue(a, b);
  ok(d.SUM === a + b && d.NOT === N.XNOR(a, b) && N.NAND(a, b) === (1 - d.FEEDBACK), "half adder " + a + b);
}
// feedback keeps U
ok(feedback("T", "T") === "T" && feedback("T", "F") === "F" && feedback("T", "U") === "U" && feedback("U", "F") === "F", "feedback AND, U kept");
ok(ringFeedback("success", "failure") === "F" && ringFeedback("success", null) === "U" && checkTruth("skipped") === "U", "GitHub checks as truth");
// ids, operations, NOT of an id
ok(IDS.length === 56 && IDS.every(isID) && FEEDBACK_OP.id === "01010111" && FEEDBACK_OP.clause === "import is kit", "56 ids, feedback op");
ok(OPERATIONS.filter(o => o.IS === 1).map(o => o.action).join() === "reference", "only reference passes IS");
for (const id of IDS) { ok(N.isNotID(N.notID(id)) && !isID(N.notID(id)) && N.notID(N.notID(id)) === id, "NOT id " + id); }
ok(N.notClauseText("import is kit") === "import is KIT" && N.notClauseText("IMPORT is kit") === "IMPORT is KIT", "NOT clause");
const space = [...IDS.map((_, i) => i), ...Object.values(OUTPUTS).map(o => o.code), ...RESERVED];
ok(new Set(space).size === 64 && Math.max(...space) === 63, "64 codes in 6 bits");
ok(renderID(IDS[0], "ib") === "id 00011111b" && renderID(IDS[0], "dc") === "dc 00011111", "profiles");
// arrangements: 7 data bits + control bit, never an id by construction
const data = B("1011101");
for (const a of [1, 2, 3, 4] as const) { const r = unarrange(arrange(data, 1, a), a); ok(r.control === 1 && r.data7.join("") === data.join(""), "arrangement " + a); }
ok(arrange(data, 1, 1).join("") === "11011101" && arrange(data, 1, 4).join("") === "10111011", "arrangements 1 and 4");
// CHNK, tel, frames, channel
const line = chnk("ל", "test", "1/1", "a|b c %");
ok(parseChnk(line).text === "a|b c %" && line.split("|").length === 5, "CHNK escape");
ok(telFrom("ל", "מ", 7) === "tel:///8C67" && readTel("tel:///9A5B")!.from === "tn" && readTel("tel:///815B")!.word === "yes", "tel lines");
const stream = new Uint8Array([...outputFrame("ib", "CHNK"), ...inputFrame(FEEDBACK_OP.id, new TextEncoder().encode(line))]);
const ch = framesToChannel(stream);
ok(/^[01]+$/.test(ch) && channelToFrames(ch).join() === stream.join(), "frames over the 0/1 channel");
const back = split(channelToFrames(ch));
ok(back.length === 2 && back[0].kind === KIND.OUTPUT && idOf(back[1].body) === "01010111", "frames split by length");
ok(N.notChannel(N.notChannel(ch)) === ch && N.notBytes(N.notBytes(stream)).join() === stream.join(), "NOT channel, NOT bytes");
ok(toChannel(fromChannel("0110")) === "0110", "channel");
// status bit 15 and its NOT
ok(passed(withStatus(0x0c67, true)) && !passed(N.notStatus(withStatus(0x0c67, true))), "status bit 15 and NOT");
// hold by parents
const live = new Set(["main", "א", "כ", "ל", "מ"]);
ok(holdByParents("ג", live).toString() === "א" && holdByParents("ו", live).toString() === "" && holdByParents("ל", live) === "deliver", "hold by parents");

// translated registry: 64 ids, 62 assigned, 2 reserved; registry byte = id(6) truth(2)
ok(R.REGISTRY.length === 64 && R.REGISTRY.filter(([f]) => f === "RESERVED").length === R.CAPACITY.RESERVED, "registry capacity");
ok(new Set(R.REGISTRY.filter(([f]) => f !== "RESERVED").map(([f]) => f)).size === R.CAPACITY.ASSIGNED, "registry names unique");
ok(R.idOfFrame("IMPORT") === 0x3b && R.idOfFrame("CTX_REG") === 0x21 && R.idOfFrame("ZIP") === 0x37, "registry ids");
for (let b = 0; b < 256; b++) { const r = R.readRegByte(b); if (r) { ok(R.regByte(r.frame as R.Frame, r.truth) === b, "registry byte " + b); } }
ok(R.readRegByte(0xf8) === null && R.readRegByte(0xfd) === null && R.readRegByte(0b01) === null, "reserved ids and truth 01 refused");
ok(R.telReg("ל", "IMPORT", "T") === "tel:///8CF8EF" && R.readTelReg("tel:///8CF8EF")!.hebrew === "ייבוא", "registry tel line");
ok(readTel("tel:///8CF8") === null && R.readTelReg("tel:///8C67") === null, "registry and clause lines do not collide");
const zr = zctx("א", "CHNK|א|map|got=yes via msg; held opaque".repeat(8));
ok(zr.roundtrip && zr.z < zr.raw && R.readTelReg(zr.tel)!.frame === "PACK", "zlib context round trip");

// the dialogue of the plan, as lines
const inbox = "success", ring = "failure";
console.log(chnk("main", "inbox", "1", String(+(checkTruth(inbox) === "T"))));
console.log(chnk("main", "ring-check", "1", String(+(checkTruth(ring) === "T"))));
console.log(chnk("main", "import is kit", "1", ringFeedback(inbox, ring)));
console.log(telFrom("main", "ל", ringFeedback(inbox, ring) === "T" ? 3 : 2));
console.log(`checks passed: ${n}`);
