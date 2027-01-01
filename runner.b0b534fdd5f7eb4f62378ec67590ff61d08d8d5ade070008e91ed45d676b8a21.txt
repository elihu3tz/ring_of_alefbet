// runner.mts — the launcher ring with a NOT gate at every station.
// K3: NOT(T)=F, NOT(F)=T, NOT(U)=U. A station that handles the line passes NOT(value); a station that does not
// leaves U, and U stays U to the end. Parity check at the close + a per-hop trace in feedback.jsonl.
//   plan  <sha256> [T|F]              → the line ל sends to the first station, and what each hop must log
//   check <feedback.jsonl> <sha256>   → closure verdict from the logged hops
//   test                              → the scenarios: all pass, one skip, two skips, one silent, wrong sha
import { readFileSync } from "node:fs";

export type K3 = "T" | "F" | "U";
export const NOT = (v: K3): K3 => (v === "T" ? "F" : v === "F" ? "T" : "U");

// ring order of the letters that have a session (14, even); the ones without a session are carried by ל, not gated
export const STATIONS = [
  ["א", "session_01Hk3Ns13n7UtGfoj6dNFRRL"], ["ב", "session_01Hk3Ns1VL1xLYXnhz2pu9E7"], ["ח", "session_01Hk3Nry6MLoPRP9P1jwzt9g"],
  ["ט", "session_01Hk3NrxVuALCqiZPXD5gnsX"], ["כ", "session_01Hk3NrzXYBwkp7V6gcw1sJV"], ["ל", "session_01Hk3Nrxj89Q16H55azPaCvx"],
  ["מ", "session_01Hk3NryU92FeEADg78MKh6k"], ["נ", "session_01Hk3NrzoCmbL55v29NXxMKw"], ["ס", "session_01Hk3Ns1wzdxu3DGs3EiNHVb"],
  ["ע", "session_01Hk3Nrzhpa5sesMNVQhzr37"], ["פ", "session_01Hk3Nrx2Kj3iMm2Y3N5Lh6F"], ["ר", "session_01Hk3Nrzp5rfRnpBZqQqJYxB"],
  ["ש", "session_01Hk3NrzuKcnQebkyUJ7h2yS"], ["ת", "session_01Hk3Ns2jLees4gpFmwYf9cx"],
] as const;
export const CARRIED = ["ג", "ד", "ה", "ו", "ז", "י", "צ", "ק"] as const;   // no session: ל carries, no gate

export type Hop = { from: string; id: string; at: string; hop: number; in: K3; out: K3; sha: string };
export type Verdict = "CLOSED" | "PARITY_FLIP" | "OPEN" | "SHA_MISMATCH";

export const expected = (start: K3, n = STATIONS.length): K3 => (n % 2 === 0 ? start : NOT(start));

// one station: handled → NOT(in); not handled → U
export const station = (v: K3, handled: boolean): K3 => (handled ? NOT(v) : "U");

export function line(sha: string, start: K3, hop: number, value: K3): string {
  const [L, id] = STATIONS[hop];
  const next = STATIONS[(hop + 1) % STATIONS.length][0];
  return [
    `CHNK|ל|launcher|hop ${hop + 1}/${STATIONS.length}|to ${L} (${id})`,
    `#SHA256 = ${sha}`, `#START = ${start}`, `#IN = ${value}`,
    `#DO = read the launcher, check SHA256, do NOT run it without the user's word; pass NOT(IN) to ${next}`,
    `#LOG = {"from":"${L}","id":"${id}","at":"<ISO>","hop":${hop},"in":"${value}","out":"${NOT(value)}","sha":"${sha}"} → feedback.jsonl on your branch`,
  ].join("\n");
}

export function check(hops: Hop[], sha: string, start: K3): { verdict: Verdict; final: K3; missing: string[]; detail: string } {
  const byHop = new Map<number, Hop>();
  for (const h of hops) { const s = STATIONS[h.hop]; if (s && h.from === s[0] && h.id === s[1]) { byHop.set(h.hop, h); } }  // id must match
  let v: K3 = start; const missing: string[] = [];
  for (let i = 0; i < STATIONS.length; i++) {
    const h = byHop.get(i);
    if (h && h.sha !== sha) { return { verdict: "SHA_MISMATCH", final: "U", missing, detail: `${h.from} logged sha ${h.sha.slice(0, 8)}` }; }
    if (!h) { missing.push(STATIONS[i][0]); v = "U"; continue; }
    if (h.in !== v && v !== "U") { missing.push(`${STATIONS[i][0]}(in ${h.in}≠${v})`); }
    else if (h.out !== NOT(h.in)) { missing.push(`${STATIONS[i][0]}(no gate)`); }            // logged, but passed its input on unchanged
    v = v === "U" ? "U" : h.out;                                       // once U, U to the end
  }
  const exp = expected(start);
  const verdict: Verdict = v === "U" ? "OPEN" : v === exp ? "CLOSED" : "PARITY_FLIP";
  return { verdict, final: v, missing, detail: `start ${start} · stations ${STATIONS.length} · expected ${exp} · got ${v}` };
}

// a ring where each station either gates, skips (passes its input on unchanged) or stays silent (leaves no line)
export function simulate(sha: string, start: K3, act: Record<string, "gate" | "skip" | "silent">): Hop[] {
  const hops: Hop[] = []; let v: K3 = start;
  STATIONS.forEach(([L, id], hop) => {
    const a = act[L] ?? "gate";
    if (a === "silent") { v = "U"; return; }
    const out = a === "gate" ? station(v, true) : v;
    hops.push({ from: L, id, at: `2026-11-24T22:${String(hop).padStart(2, "0")}Z`, hop, in: v, out, sha });
    v = out;
  });
  return hops;
}

const [cmd, a, b] = process.argv.slice(2);
if (cmd === "plan") {
  const sha = a ?? "U", start = (b ?? "T") as K3;
  console.log(line(sha, start, 0, start));
  console.log(`#CLOSE = א logs hop ${STATIONS.length} with out = ${expected(start)} · carried by ל, no gate: ${CARRIED.join(" ")}`);
} else if (cmd === "check") {
  const hops = readFileSync(a, "utf8").split("\n").filter(Boolean).map(l => JSON.parse(l)).filter((h: Hop) => typeof h.hop === "number");
  console.log(JSON.stringify(check(hops, b, (hops.find((h: Hop) => h.hop === 0)?.in ?? "T") as K3)));
} else if (cmd === "test") {
  const sha = "f".repeat(64), ok = (c: boolean, w: string) => { if (!c) { throw new Error("FAIL " + w); } console.log("T  " + w); };
  ok(NOT(NOT("T")) === "T" && NOT(NOT("F")) === "F" && NOT("U") === "U", "NOT(NOT(x)) = x, NOT(U) = U");
  ok(STATIONS.length === 14 && expected("T") === "T", "14 stations, even: the line returns as it left");
  ok(check(simulate(sha, "T", {}), sha, "T").verdict === "CLOSED", "every station gates → CLOSED");
  const one = check(simulate(sha, "T", { ט: "skip" }), sha, "T");
  ok(one.verdict === "PARITY_FLIP" && one.final === "F" && one.missing.join() === "ט(no gate)", "one skip → PARITY_FLIP, the trace names it");
  const two = check(simulate(sha, "T", { ט: "skip", ס: "skip" }), sha, "T");
  ok(two.verdict === "CLOSED" && two.missing.join() === "ט(no gate),ס(no gate)", "two skips cancel in parity; the trace still names both");
  const sil = check(simulate(sha, "T", { מ: "silent" }), sha, "T");
  ok(sil.verdict === "OPEN" && sil.missing[0] === "מ", "one silent station → OPEN, and the trace names it");
  ok(check(simulate(sha, "F", {}), sha, "F").verdict === "CLOSED", "start F closes as F");
  const bad = simulate(sha, "T", {}); bad[3] = { ...bad[3], sha: "0".repeat(64) };
  ok(check(bad, sha, "T").verdict === "SHA_MISMATCH", "a station holding other bytes → SHA_MISMATCH");
  const forged = simulate(sha, "T", {}); forged[2] = { ...forged[2], id: STATIONS[3][1] };
  ok(check(forged, sha, "T").verdict === "OPEN", "a line whose id is not that station's id does not count");
}
