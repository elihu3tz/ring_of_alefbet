// console.mts — write the ring's live state with console.log, and append the same lines to the tracked console.log (append only).
// Each letter line is also what that letter's own branch gets in its console.log (one commit per letter).
// Run: node --experimental-strip-types wake/live/console.mts wake/live/status.json console.log [letter]
import { readFileSync, appendFileSync, writeFileSync } from "node:fs";
const [statusPath, logPath, only] = process.argv.slice(2);
const s = JSON.parse(readFileSync(statusPath, "utf8"));
const line = ([L, id, state, since]: [string, string | null, string, string | null]) =>
  `${L.padEnd(2)} ${state === "no session" ? "-".padEnd(34) : id!.padEnd(34)} ${state}${since ? " since " + since : ""} · relay #${s.relay.issue}: ${id ? (L === "ל" ? "sender" : `delivered, read ${state.startsWith("connected") ? "T" : "U"}`) : "nothing to deliver"}`;
if (only) {                                                // one letter's file for its own branch
  const row = s.letters.find((r: any) => r[0] === only);
  const text = `== ring live · ${s.at} · ${only} ==\n${line(row)}\n`;
  writeFileSync(logPath, text); console.log(text.trimEnd()); process.exit(0);
}
const out = [
  "", `== ring live · ${s.at} · ${s.source} ==`,
  ...s.letters.map(line),
  `relay #${s.relay.issue} wave ${s.relay.wave.length} comments · delivered ${s.relay.delivered}/14 · read ${s.relay.read}/14 · report ${s.relay.report}`,
  "== ring live end ==", "",
].join("\n");
console.log(out);
appendFileSync(logPath, out);
