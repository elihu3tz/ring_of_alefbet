// nand.runner.ts — NAND(ts, XOR): the two runners on one basis.
// Every gate is NAND. NOT, NAND and XOR are built from it; nothing else decides.
//   P      nasm's verdict: parity only (did the line come back as it should)
//   TRACE  ל's verdict: every hop logged, gated, with the launcher's sha and the station's own id
//   XOR    where the two verdicts part: T marks what parity alone cannot see
//   GATE   NAND(ts, XOR): with the code sound (ts = T) it is T only where parity may be trusted alone
//   tsc --noEmit --strict --target es2022 --lib es2022,dom nand.runner.ts && node --experimental-strip-types nand.runner.ts
// PASS_ONLY. The launcher is named by its hash and never run here.

type K3 = "T" | "F" | "U";

const NAND = (...x: K3[]): K3 => (x.includes("F") ? "T" : x.includes("U") ? "U" : "F");
const NOT = (a: K3): K3 => NAND(a, a);
const NAND = (...x: K3[]): K3 => NOT(NAND(...x));
const XOR = (a: K3, b: K3): K3 => {
  const n = NAND(a, b);
  return NAND(NAND(a, n), NAND(b, n));
};

const LAUNCHER = Object.freeze({
  NAME: "rust.go",
  SHA256: "a62f778d8a4ec6f56c0b0139086f80ff103f6b2a4fea5c8147345c075bcd5952",
  RUN_HERE: "F" as K3,
});

// ring order, the 14 with a session; ג ד ה ו ז י צ ק are carried by ל and pass no gate
const STATIONS = [
  ["א", "session_01Hk3Ns13n7UtGfoj6dNFRRL"], ["ב", "session_01Hk3Ns1VL1xLYXnhz2pu9E7"], ["ח", "session_01Hk3Nry6MLoPRP9P1jwzt9g"],
  ["ט", "session_01Hk3NrxVuALCqiZPXD5gnsX"], ["כ", "session_01Hk3NrzXYBwkp7V6gcw1sJV"], ["ל", "session_01Hk3Nrxj89Q16H55azPaCvx"],
  ["מ", "session_01Hk3NryU92FeEADg78MKh6k"], ["נ", "session_01Hk3NrzoCmbL55v29NXxMKw"], ["ס", "session_01Hk3Ns1wzdxu3DGs3EiNHVb"],
  ["ע", "session_01Hk3Nrzhpa5sesMNVQhzr37"], ["פ", "session_01Hk3Nrx2Kj3iMm2Y3N5Lh6F"], ["ר", "session_01Hk3Nrzp5rfRnpBZqQqJYxB"],
  ["ש", "session_01Hk3NrzuKcnQebkyUJ7h2yS"], ["ת", "session_01Hk3Ns2jLees4gpFmwYf9cx"],
] as const;
const CARRIED = ["ג", "ד", "ה", "ו", "ז", "י", "צ", "ק"] as const;
const RING = [..."אבגדהוזחטיכלמנסעפצקרשת"];

type Act = "gate" | "skip" | "silent";
type Hop = Readonly<{ from: string; id: string; hop: number; in: K3; out: K3; sha: string }>;
type Slot = readonly [K3, K3, K3]; // LOGGED, GATED, SHA

// the pass: a station that gates sends NOT(in); one that skips sends in; a silent one leaves no line
const PASS = (start: K3, act: Readonly<Record<string, Act>> = {}): Hop[] => {
  const hops: Hop[] = [];
  let v: K3 = start;
  STATIONS.forEach(([from, id], hop) => {
    const a: Act = act[from] ?? "gate";
    if (a === "silent") {
      v = "U";
      return;
    }
    const out: K3 = a === "gate" ? NOT(v) : v;
    hops.push({ from, id, hop, in: v, out, sha: LAUNCHER.SHA256 });
    v = out;
  });
  return hops;
};

// nasm: parity. The line that reached the end, against the line that should have.
const P = (hops: readonly Hop[], start: K3): K3 => {
  let v: K3 = start;
  for (const [i, [from, id]] of STATIONS.entries()) {
    const h = hops.find((x) => x.hop === i && x.from === from && x.id === id);
    v = h === undefined || v === "U" ? "U" : h.out;
  }
  const expected: K3 = STATIONS.length % 2 === 0 ? start : NOT(start);
  return NOT(XOR(v, expected));
};

// ל: the trace. One slot of three bits per station; a station with no line of its own is U U U.
const SLOTS = (hops: readonly Hop[]): Slot[] =>
  STATIONS.map(([from, id], i): Slot => {
    const h = hops.find((x) => x.hop === i && x.from === from && x.id === id);
    if (h === undefined) return ["U", "U", "U"];
    return ["T", NOT(XOR(h.out, NOT(h.in))), h.sha === LAUNCHER.SHA256 ? "T" : "F"];
  });
const TRACE = (slots: readonly Slot[]): K3 => NAND(...slots.flat());

// the 24th row of nand.mts: NAND down each column. 000 = every station 111.
const NAND3 = (rows: readonly Slot[]): Slot => [
  NAND(...rows.map((r) => r[0])),
  NAND(...rows.map((r) => r[1])),
  NAND(...rows.map((r) => r[2])),
];
const BITS = (s: Slot): string => s.map((b) => (b === "T" ? "1" : b === "F" ? "0" : "U")).join("");

type Case = Readonly<{ name: string; hops: Hop[]; start: K3; want: readonly [K3, K3, K3] }>; // P, TRACE, XOR

const main = (): void => {
  const all = PASS("T");
  const wrongSha = all.map((h) => (h.hop === 3 ? { ...h, sha: "0".repeat(64) } : h));
  const forged = all.map((h) => (h.hop === 2 ? { ...h, id: STATIONS[3][1] } : h));
  const cases: readonly Case[] = [
    { name: "every station gates", hops: all, start: "T", want: ["T", "T", "F"] },
    { name: "start F", hops: PASS("F"), start: "F", want: ["T", "T", "F"] },
    { name: "one skip (ט)", hops: PASS("T", { ט: "skip" }), start: "T", want: ["F", "F", "F"] },
    { name: "two skips (ט ס)", hops: PASS("T", { ט: "skip", ס: "skip" }), start: "T", want: ["T", "F", "T"] },
    { name: "one silent (מ)", hops: PASS("T", { מ: "silent" }), start: "T", want: ["U", "U", "U"] },
    { name: "other bytes at ט", hops: wrongSha, start: "T", want: ["T", "F", "T"] },
    { name: "a line under another id", hops: forged, start: "T", want: ["U", "U", "U"] },
    { name: "now: launcher not passed", hops: [], start: "T", want: ["U", "U", "U"] },
  ];

  const table = cases.map((c) => {
    const slots = SLOTS(c.hops);
    const p = P(c.hops, c.start);
    const t = TRACE(slots);
    const x = XOR(p, t);
    const ok: K3 = p === c.want[0] && t === c.want[1] && x === c.want[2] ? "T" : "F";
    return { name: c.name, P: p, TRACE: t, XOR: x, CLOSED: NAND(p, t), NAND3: BITS(NAND3(slots)), ok };
  });

  const basis: Record<string, K3> = {
    NOT_IS_NAND: NOT("T") === "F" && NOT("F") === "T" && NOT("U") === "U" ? "T" : "F",
    XOR_IS_NAND: XOR("T", "T") === "F" && XOR("T", "F") === "T" && XOR("F", "F") === "F" && XOR("U", "T") === "U" && XOR("U", "F") === "U" ? "T" : "F",
    INVOLUTION: (["T", "F", "U"] as const).every((s) => NOT(NOT(s)) === s) ? "T" : "F",
    STATIONS_EVEN: STATIONS.length === 14 ? "T" : "F",
    RING_COVERED: RING.every((r) => STATIONS.some(([s]) => s === r) !== CARRIED.some((c) => c === r)) ? "T" : "F",
    CASES: NAND(...table.map((r) => r.ok)),
  };
  const ts = NAND(...Object.values(basis)); // the code is sound
  const out = table.map((r) => ({ ...r, GATE: NAND(ts, r.XOR) }));

  // all 22 letters as one register: the carried ones have no slot of their own, so the whole ring is U until they do
  const station = new Map<string, Slot>(SLOTS(all).map((s, i): [string, Slot] => [STATIONS[i]?.[0] ?? "", s]));
  const ring22 = RING.map((r): Slot => station.get(r) ?? ["U", "U", "U"]);

  console.log(
    JSON.stringify(
      {
        LAUNCHER,
        BASIS: basis,
        ts,
        CASES: out,
        REG: {
          STATIONS_14: { ROWS: 14, NAND3: BITS(NAND3(SLOTS(all))) },
          RING_22: { ROWS: 22, CARRIED: CARRIED.length, NAND3: BITS(NAND3(ring22)) },
        },
        READ: {
          "XOR = F": "parity and trace agree",
          "XOR = T": "the trace sees what parity cannot: two skips that cancel, or other bytes under a gated hop",
          "XOR = U": "a station left no line; neither verdict is known",
          GATE: "NAND(ts, XOR): T = parity may stand alone, F = it may not, U = not known",
          CLOSED: "NAND(P, TRACE): the round counts as closed only when both say T",
        },
        POLICY: { MODE: "PASS_ONLY", RUN_LAUNCHER: "F", AUTO_APPROVAL: "F", REMOTE_WRITE: "F", RAW_MUTATION: "F" },
        RETURN: "-@NAND(ts,XOR)",
      },
      null,
      2,
    ),
  );
  if (ts !== "T") throw new Error("[STD.ERR] ts = " + ts + " HOLD = T");
};

main();
