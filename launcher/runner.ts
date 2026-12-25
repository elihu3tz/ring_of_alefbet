// runner.ts — the launcher's pass around the ring, one NOT at every station.
// Two strands woven: nasm's parity rule (a station turns the line) and ל's policy.not gate (X = v -> NOT_X = ¬v).
//   tsc --noEmit --strict --target es2022 --lib es2022,dom runner.ts && node --experimental-strip-types runner.ts
// PASS_ONLY: the runner moves a line and records each hop. It never runs the launcher and writes nowhere.

type Truth = "T" | "F" | "U";
type Fields = Readonly<Record<string, Truth>>;

const NOT = (s: Truth): Truth => (s === "T" ? "F" : s === "F" ? "T" : "U");
const NAND = (...s: Truth[]): Truth => (s.includes("U") ? "U" : s.includes("F") ? "F" : "T");

// ל's gate. The name turns with the value, so no fact changes: GATE(GATE(P)) = P, and U stays U.
const GATE = (p: Fields): Fields =>
  Object.fromEntries(Object.entries(p).map(([k, v]) => [k.startsWith("NOT_") ? k.slice(4) : `NOT_${k}`, NOT(v)]));

// ---------------------------------------------------------------- strand 1: nasm's answer
const NASM: Fields = {
  READ_FIRST: "T",
  DISTRIBUTE: "T",
  SERIAL_ROUND: "T",
  LOG_EACH_STEP: "T",
  RUN_AT_OTHERS: "F",
  PASS_THROUGH_NO_SESSION: "F",
  MESSAGE_L: "F",
  CLOSE_WHILE_OFFLINE: "F",
  CLOSED_MEANS: "U",
  ORDER: "U",
  GAP_RULE: "U",
  RUN_OR_HOLD: "U",
};

// ---------------------------------------------------------------- strand 2: ל's answer, as ל gave it (already through the gate)
const L_NOT: Fields = {
  NOT_READ_FIRST: "F",
  NOT_PASS_IN_RING: "F",
  NOT_SHA_PER_HOP: "F",
  NOT_RELAY_FOR_NO_SESSION: "F",
  NOT_FOLLOW_UNTIL_CLOSED: "F",
  NOT_RUN_FOR_A_LETTER: "T",
  NOT_AUTO_APPROVAL: "T",
  NOT_MOVES_WHILE_OFFLINE: "T",
  NOT_REACH_NASM: "T",
  NOT_LETTERS_CONNECTED: "T",
  NOT_RING_CLOSED: "T",
  NOT_LAUNCHER_HERE: "T",
  NOT_KNOWN_WHEN_HOST_BACK: "U",
};
const L: Fields = GATE(L_NOT);

// ---------------------------------------------------------------- the weave
// Where both strands name a field they must agree. ל's fields propose an answer to nasm's four U;
// a proposal is not the user's word, so USER_CONFIRMED stays U.
const SETTINGS = Object.freeze({
  CLOSED_MEANS: { value: "LINE_BACK_AT_א", from: "ל FOLLOW_UNTIL_CLOSED", USER_CONFIRMED: "U" as Truth },
  ORDER: { value: "LETTER_TO_NEIGHBOUR", from: "ל PASS_IN_RING", USER_CONFIRMED: "U" as Truth },
  GAP_RULE: { value: "ל_CARRIES_PAST", from: "ל RELAY_FOR_NO_SESSION", USER_CONFIRMED: "U" as Truth },
  RUN_OR_HOLD: { value: "HOLD", from: "ל RUN_FOR_A_LETTER = F, AUTO_APPROVAL = F", USER_CONFIRMED: "U" as Truth },
});

const WEAVE = (a: Fields, b: Fields): string[] => {
  const ka = Object.keys(a);
  const kb = Object.keys(b);
  const out: string[] = [];
  for (let i = 0; i < Math.max(ka.length, kb.length); i++) {
    const x = ka[i];
    const y = kb[i];
    if (x !== undefined) out.push(`1|${x} = ${a[x]}`);
    if (y !== undefined) out.push(`2|${y} = ${b[y]}`);
  }
  return out;
};

const UNWEAVE = (strand: readonly string[]): [Fields, Fields] => {
  const out: [Record<string, Truth>, Record<string, Truth>] = [{}, {}];
  for (const line of strand) {
    const k = line.startsWith("1|") ? 0 : 1;
    const [name, value] = line.slice(2).split(" = ");
    if (name === undefined || (value !== "T" && value !== "F" && value !== "U")) throw new Error(`WEAVE: bad line ${line}`);
    out[k][name] = value;
  }
  return out;
};

// ---------------------------------------------------------------- the ring
const RING = [..."אבגדהוזחטיכלמנסעפצקרשת"];
const SESSION: ReadonlySet<string> = new Set([..."אבחטכלמנסעפרשת"]);
const CARRIER = "ל";

type Kind = "STATION" | "SKIPPED" | "SILENT" | "CARRIED";
type Hop = Readonly<{ seq: number; row: string; kind: Kind; in: Truth; out: Truth; by: string; sha256: string }>;
type Round = Readonly<{ sent: Truth; back: Truth; expected: Truth; stations: number; hops: Hop[]; CLOSED: Truth; HOLD: Truth }>;

const SHA256 = async (text: string): Promise<string> =>
  Array.from(new Uint8Array(await crypto.subtle.digest("SHA-256", new TextEncoder().encode(text))), (b) =>
    b.toString(16).padStart(2, "0"),
  ).join("");

// answered: stations that took the line and turned it. skipped: stations that passed it on unturned.
// Every other station with a session is silent, and the line is U from there on.
const RUN = async (sent: Truth, answered: ReadonlySet<string>, skipped: ReadonlySet<string> = new Set()): Promise<Round> => {
  const hops: Hop[] = [];
  let line: Truth = sent;
  let stations = 0;
  for (const [seq, row] of RING.entries()) {
    const before: Truth = line;
    let kind: Kind;
    let by = row;
    if (!SESSION.has(row)) {
      if (L["RELAY_FOR_NO_SESSION"] !== "T") throw new Error("no gap rule");
      kind = "CARRIED";
      by = CARRIER;
    } else {
      stations++;
      if (answered.has(row)) {
        kind = "STATION";
        line = NOT(line);
      } else if (skipped.has(row)) {
        kind = "SKIPPED";
      } else {
        kind = "SILENT";
        line = "U";
      }
    }
    hops.push({ seq, row, kind, in: before, out: line, by, sha256: await SHA256(`${seq}|${row}|${kind}|${before}|${line}`) });
  }
  const expected: Truth = stations % 2 === 0 ? sent : NOT(sent);
  const CLOSED: Truth = line === "U" || sent === "U" ? "U" : line === expected ? "T" : "F";
  return { sent, back: line, expected, stations, hops, CLOSED, HOLD: CLOSED === "T" ? "F" : "T" };
};

// The launcher itself: ENABLE needs the launcher here, the user's word, and a closed round. AUTO_APPROVAL is F.
const ENABLE = (round: Round, launcherHere: Truth, userWord: Truth): Truth =>
  L["AUTO_APPROVAL"] === "F" ? NAND(launcherHere, userWord, round.CLOSED) : "F";

// ---------------------------------------------------------------- std
const main = async (): Promise<void> => {
  const strand = WEAVE(NASM, L);
  const [n2, l2] = UNWEAVE(strand);
  const same = (a: unknown, b: unknown): boolean => JSON.stringify(a) === JSON.stringify(b);
  const shared = Object.keys(NASM).filter((k) => k in L);

  const all = new Set(SESSION);
  const none: ReadonlySet<string> = new Set();
  const now = await RUN("T", none);
  const full = await RUN("T", all);
  const oneSkipped = await RUN("T", new Set([...all].filter((r) => r !== "ס")), new Set(["ס"]));
  const oneSilent = await RUN("T", new Set([...all].filter((r) => r !== "ס")));

  const checks: Record<string, Truth> = {
    GATE_INVOLUTION: same(GATE(GATE(NASM)), NASM) && same(GATE(GATE(L_NOT)), L_NOT) ? "T" : "F",
    GATE_KEEPS_U: GATE(NASM)["NOT_ORDER"] === "U" && L["KNOWN_WHEN_HOST_BACK"] === "U" ? "T" : "F",
    STRANDS_AGREE: shared.every((k) => NASM[k] === L[k]) ? "T" : "F",
    UNWEAVE_OF_WEAVE: same(n2, NASM) && same(l2, L) ? "T" : "F",
    STATIONS_EVEN: full.stations === 14 && full.stations % 2 === 0 ? "T" : "F",
    FULL_ROUND_RETURNS_SENT: full.back === "T" && full.CLOSED === "T" ? "T" : "F",
    ONE_SKIPPED_RETURNS_NOT: oneSkipped.back === "F" && oneSkipped.CLOSED === "F" ? "T" : "F",
    ONE_SILENT_RETURNS_U: oneSilent.back === "U" && oneSilent.CLOSED === "U" ? "T" : "F",
    CARRIED_NEVER_TURNS: full.hops.filter((h) => h.kind === "CARRIED").every((h) => h.in === h.out && h.by === CARRIER) ? "T" : "F",
    NO_RUN_WITHOUT_WORD: ENABLE(full, "T", "U") === "U" && ENABLE(full, "T", "F") === "F" && ENABLE(now, "T", "T") === "U" ? "T" : "F",
  };
  const states = Object.values(checks);
  const pack = (p: (s: Truth) => boolean): string => states.map((s) => (p(s) ? "1" : "0")).join("");

  for (const line of strand) console.log(line);
  for (const hop of now.hops) console.log(JSON.stringify(hop)); // feedback.jsonl, one line per hop, to stdout only
  console.log(
    JSON.stringify(
      {
        SETTINGS,
        NOW: { sent: now.sent, back: now.back, CLOSED: now.CLOSED, HOLD: now.HOLD, LAUNCHER_HERE: L["LAUNCHER_HERE"], ENABLE: ENABLE(now, L["LAUNCHER_HERE"] ?? "U", "U") },
        ROUNDS: {
          ALL_14_ANSWER: { back: full.back, expected: full.expected, CLOSED: full.CLOSED },
          ONE_SKIPPED: { back: oneSkipped.back, expected: oneSkipped.expected, CLOSED: oneSkipped.CLOSED },
          ONE_SILENT: { back: oneSilent.back, expected: oneSilent.expected, CLOSED: oneSilent.CLOSED },
        },
        CHECKS: checks,
        REG: { WIDTH: states.length, VALUE: pack((s) => s === "T"), VALIDITY: pack((s) => s !== "U"), UNKNOWN: pack((s) => s === "U"), NAND: NAND(...states) },
        POLICY: { MODE: "PASS_ONLY", RUN_LAUNCHER: "F", AUTO_APPROVAL: "F", REMOTE_WRITE: "F", RAW_MUTATION: "F" },
        RETURN: "-@NOT(ANSWER)",
      },
      null,
      2,
    ),
  );
  if (NAND(...states) !== "T") throw new Error("[STD.ERR] ASSERT = " + NAND(...states) + " HOLD = T");
};

main();
