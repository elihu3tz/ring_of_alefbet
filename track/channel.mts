// channel.mts — the GitHub conversation channel for the reconstruction track.
// The channel is an issue; each comment is one message. A source message is:
//
//   CHNK|<from>|track|SOURCE_0N/<SLOT>|ORIGIN=CLAUDE|CHATGPT|UNKNOWN
//   ~~~raw
//   <the bytes, exactly as they came>
//   ~~~
//
// Rules from manifest.ini, applied as written:
//   INCLUDE      only ORIGIN=CLAUDE is taken into a slot (raw text, code, frames), in comment order.
//   EXCLUDE      ORIGIN=CHATGPT is marked F and kept in the log; it is never taken into a slot.
//   PRESERVATION the raw block is saved byte for byte: no trimming, no newline change, no merging of repeats.
//   VERIFICATION with no access to the original chat, BYTE_FOR_BYTE_IDENTITY stays U for every slot;
//                a sha256 is recorded so later copies can be compared with this one.
// Ledger per slot: T = at least one CLAUDE block, F = only CHATGPT blocks, U = nothing or ORIGIN=UNKNOWN.
// Exit code: 0 every slot T, 1 a slot is F, 2 otherwise (some slot U).
//
// Run: gh api repos/elihu3tz/ring_of_alefbet/issues/<n>/comments --paginate > comments.json
//      node --experimental-strip-types track/channel.mts track/manifest.ini comments.json track
import { readFileSync, writeFileSync, mkdirSync } from "node:fs";
import { createHash } from "node:crypto";

type Truth = "T" | "F" | "U";
const [manifestPath, commentsPath, outDir = "track"] = process.argv.slice(2);

// slots, in the manifest's own order
const slots: string[] = [];
let section = "";
for (const line of readFileSync(manifestPath, "utf8").split("\n")) {
  const h = /^\[(.+)\]$/.exec(line);
  if (h) { section = h[1]; continue; }
  if (/^SOURCE_\d+$/.test(section) && line !== "") { slots.push(`${section}/${line}`); }
}

const comments: { id: number; user: { login: string }; created_at: string; body: string }[] =
  JSON.parse(readFileSync(commentsPath, "utf8"));
const HEAD = /^CHNK\|([^|\r\n]*)\|track\|(SOURCE_\d+\/[^|\r\n]+)\|ORIGIN=(CLAUDE|CHATGPT|UNKNOWN)\r?\n~~~raw\r?\n/;

const state = new Map<string, Truth>(slots.map(s => [s, "U"]));
const log: string[] = [];
mkdirSync(`${outDir}/raw`, { recursive: true });
let seq = 0;
for (const c of comments) {
  const m = HEAD.exec(c.body);
  if (!m) { continue; }                                   // not a source message: talk, left as it is
  // GitHub drops some invisible characters (seen: U+200F) from comment text. An optional ~~~b64 block after the raw
  // block carries the exact bytes; then the readable block must equal them with invisible format characters removed.
  // (anything after the closing fence, such as a footer the posting tool adds, is not part of the message)
  const b64 = /\r?\n~~~b64\r?\n([A-Za-z0-9+/=\r\n]+?)\r?\n~~~(?:\r?\n[\s\S]*)?$/.exec(c.body);
  const body = b64 ? c.body.slice(0, b64.index) : c.body;
  // the browser stores CRLF; the line break that belongs to the closing fence is not part of the bytes
  const start = m[0].length, nl = body.lastIndexOf("\n~~~"), end = nl > 0 && body[nl - 1] === "\r" && nl - 1 >= start ? nl - 1 : nl;
  if (end < start - 1) { log.push(`CHNK|${m[1]}|track|${m[2]}|F no closing ~~~ (comment ${c.id})`); continue; }
  const shown = body.slice(start, end);
  let raw = Buffer.from(shown, "utf8"), note = "";
  if (b64) {
    raw = Buffer.from(b64[1].replace(/\s/g, ""), "base64");
    const visible = raw.toString("utf8").replace(/\p{Cf}/gu, "");
    if (visible !== shown.replace(/\p{Cf}/gu, "")) { log.push(`CHNK|${m[1]}|track|${m[2]}|F b64 and readable block disagree (comment ${c.id})`); continue; }
    note = ` b64=T github_dropped_bytes=${raw.length - Buffer.byteLength(shown, "utf8")}`;
  }
  const sha = createHash("sha256").update(raw).digest("hex");
  const [, from, slot, origin] = m;
  seq++;
  if (!state.has(slot)) { log.push(`CHNK|${from}|track|${slot}|F not a slot of the manifest (comment ${c.id})`); continue; }
  if (origin === "CHATGPT") { log.push(`CHNK|${from}|track|${slot}|F excluded ORIGIN=CHATGPT sha8=${sha.slice(0, 8)} (comment ${c.id})`); if (state.get(slot) === "U") { state.set(slot, "F"); } continue; }
  if (origin === "UNKNOWN") { log.push(`CHNK|${from}|track|${slot}|U ORIGIN=UNKNOWN sha8=${sha.slice(0, 8)} (comment ${c.id})`); continue; }
  const file = `${outDir}/raw/${String(seq).padStart(3, "0")}.${slot.replace("/", ".")}.${sha.slice(0, 8)}`;
  writeFileSync(file, raw);
  state.set(slot, "T");
  log.push(`CHNK|${from}|track|${slot}|T bytes=${raw.length} sha256=${sha} by=${c.user.login} at=${c.created_at} file=${file}${note} BYTE_FOR_BYTE_IDENTITY=U`);
}

const ledger = [...state].map(([s, t]) => `${t} ${s}`);
const count = (t: Truth) => ledger.filter(l => l[0] === t).length;
const out = [
  `# ledger ${slots.length} slots: T=${count("T")} F=${count("F")} U=${count("U")}`,
  ...ledger, "", "# log, in comment order", ...log,
].join("\n") + "\n";
writeFileSync(`${outDir}/ledger.cells`, out);
process.stdout.write(out);
process.exit(count("F") ? 1 : count("U") ? 2 : 0);
