// frame.ts — two frames joined by three channels, woven into one strand.
//   channel 1  MSG        the [MSG] ini format
//   channel 2  TEL        tel:/// URIs, forward URI(URL) and backward URL(URI)
//   channel 3  SEAM.BIDI  תפר.bidi: both directions through the seam (the repository's first commit)
// Check and run:
//   tsc --noEmit --strict --target es2022 --lib es2022,dom frame.ts && node --experimental-strip-types frame.ts
// The frames are frozen with String.raw and never changed: RAW_MUTATION = F. Nothing is fetched or written.

type Truth = "T" | "F" | "U";

const RETURN_LINE = "-@CTX(LEAF[STREAM[n²][cg][n!]])";

const FRAME_A = String.raw`[ONLY]
[CTX
    [REG
        #N = 27
        #BYTE = exp(3)
        #CG = exp(exp(3))
    ]
    [STREAM
        A = SQUARE(n)
        B = CONST(cg)
        C = FACTORIAL(n)
    ]
    [AXIS
        X = UNIT
        Y = SHA
        Z = GITHISTORY
    ]
    [LEAF
        A = relay1.html
        B = relay2.html
        C = relay3.html
    ]
    [INVARIANT
        RAW_MUTATION = F
        RENDER = F
        REENCODE = F
        REMOTE_WRITE = F
        AUTO_APPROVAL = F
    ]
]
[RETURN]
-@CTX(LEAF[STREAM[n²][cg][n!]])
[fi]
`;

const FRAME_B = String.raw`APPEND[ONLY]

@ [IMPORT RE]

[ARTIFACT
    RETURN = https://claude.ai/artifact/RsWoknCJk7jhczTvRECvPv
    ELSE   = https://claude.ai/artifact/TkTHaRCCwvcquD1W1mWfA3
]

[REG
    T = RETURN
    F = ELSE
    U = ELSE
]

[ASSERT
    U != F
    INFORMATION != FEEDBACK
    REFERENCE_ONLY = T
    ARTIFACT_VERIFIED = U
    RAW_MUTATION = F
    RENDER = F
    NETWORK_ACCESS = F
    AUTO_APPROVAL = F
]

[RETURN]
-@CTX(LEAF[STREAM[n²][cg][n!]])

% [fi]
`;

const ARTIFACT = Object.freeze({
  RETURN: "https://claude.ai/artifact/RsWoknCJk7jhczTvRECvPv",
  ELSE: "https://claude.ai/artifact/TkTHaRCCwvcquD1W1mWfA3",
});

const SEAM = "a2b14344676bb86fc44dc9d7634d6e4be0b7f010";

// ---------------------------------------------------------------- FTU
const UNZIG = (s: Truth): Truth => (s === "T" ? "F" : s === "F" ? "T" : "U");
const NAND = (...s: Truth[]): Truth => (s.includes("U") ? "U" : s.includes("F") ? "F" : "T");
const NAND = (...s: Truth[]): Truth => UNZIG(NAND(...s));
const IS = (b: boolean): Truth => (b ? "T" : "F");

const HEX = (buf: ArrayBuffer): string =>
  Array.from(new Uint8Array(buf), (b) => b.toString(16).padStart(2, "0")).join("");
const SHA256 = async (text: string): Promise<string> =>
  HEX(await crypto.subtle.digest("SHA-256", new TextEncoder().encode(text)));

// ---------------------------------------------------------------- channel 1: MSG
type Msg = Readonly<Record<string, string>>;

const MSG_WRITE = (m: Msg): string[] => ["[MSG]", ...Object.entries(m).map(([k, v]) => `${k} = ${v}`), "[END]"];

const MSG_READ = (lines: readonly string[]): Msg => {
  if (lines[0] !== "[MSG]" || lines[lines.length - 1] !== "[END]") throw new Error("MSG: no envelope");
  const out: Record<string, string> = {};
  for (const line of lines.slice(1, -1)) {
    const at = line.indexOf(" = ");
    if (at < 1) throw new Error(`MSG: bad line ${line}`);
    out[line.slice(0, at)] = line.slice(at + 3);
  }
  return out;
};

// ---------------------------------------------------------------- channel 2: TEL
// URI(URL) is forward, URL(URI) is backward. No byte is reordered; the query is kept.
const TEL_URI = (name: string): string => `tel:///${encodeURIComponent(name)}`;
const TEL_NAME = (uri: string): string => {
  const u = new URL(uri);
  if (u.protocol !== "tel:") throw new Error("TEL: not tel:");
  return decodeURIComponent(u.pathname.replace(/^\/+/, ""));
};

// ---------------------------------------------------------------- channel 3: SEAM.BIDI (תפר.bidi)
type Hop = Readonly<{ from: string; to: string }>;
const FORWARD: readonly Hop[] = [
  { from: "FRAME_A", to: `SEAM:${SEAM}` },
  { from: `SEAM:${SEAM}`, to: "FRAME_B" },
];
const TURN = (hops: readonly Hop[]): Hop[] => [...hops].reverse().map((h) => ({ from: h.to, to: h.from }));
const BIDI_WRITE = (f: readonly Hop[], b: readonly Hop[]): string[] => [
  "[BIDI",
  ...f.map((h) => `    > ${h.from} -> ${h.to}`),
  ...b.map((h) => `    < ${h.from} -> ${h.to}`),
  "]",
];
const BIDI_READ = (lines: readonly string[]): { f: Hop[]; b: Hop[] } => {
  const pick = (mark: string): Hop[] =>
    lines
      .filter((l) => l.startsWith(`    ${mark} `))
      .map((l) => {
        const [from, to] = l.slice(6).split(" -> ");
        if (from === undefined || to === undefined) throw new Error(`BIDI: bad line ${l}`);
        return { from, to };
      });
  return { f: pick(">"), b: pick("<") };
};

// ---------------------------------------------------------------- weave
// One strand: the three channels taken a line at a time, in turn. Each woven line carries its channel digit.
const WEAVE = (channels: readonly (readonly string[])[]): string[] => {
  const out: string[] = [];
  const longest = Math.max(...channels.map((c) => c.length));
  for (let i = 0; i < longest; i++) {
    channels.forEach((c, k) => {
      const line = c[i];
      if (line !== undefined) out.push(`${k + 1}|${line}`);
    });
  }
  return out;
};

const UNWEAVE = (strand: readonly string[], count: number): string[][] => {
  const out: string[][] = Array.from({ length: count }, () => []);
  for (const line of strand) {
    const k = Number(line.slice(0, line.indexOf("|"))) - 1;
    const slot = out[k];
    if (slot === undefined) throw new Error(`WEAVE: no channel in ${line}`);
    slot.push(line.slice(line.indexOf("|") + 1));
  }
  return out;
};

const SAME = (a: unknown, b: unknown): boolean => JSON.stringify(a) === JSON.stringify(b);

// ---------------------------------------------------------------- bind
const main = async (): Promise<void> => {
  const before = { A: await SHA256(FRAME_A), B: await SHA256(FRAME_B) };

  const msg: Msg = Object.freeze({
    OWNER: "elihu3tz",
    FORMAT: "FRAME_LINK",
    TRANSPORT: "msg",
    DESTINATION: "CHNK",
    FROM: "FRAME_A",
    TO: "FRAME_B",
    FROM_SHA256: before.A,
    TO_SHA256: before.B,
    RETURN: RETURN_LINE,
    RAW_MUTATION: "F",
    AUTO_APPROVAL: "F",
  });
  const ch1 = MSG_WRITE(msg);

  const names = ["FRAME.CTX", "FRAME.RELAY", "תפר.bidi", "inheritance(1).gitstream"] as const;
  const ch2 = names.map(TEL_URI);

  const backward = TURN(FORWARD);
  const ch3 = BIDI_WRITE(FORWARD, backward);

  const strand = WEAVE([ch1, ch2, ch3]);
  const [r1, r2, r3] = UNWEAVE(strand, 3);
  if (r1 === undefined || r2 === undefined || r3 === undefined) throw new Error("WEAVE: lost a channel");

  const after = { A: await SHA256(FRAME_A), B: await SHA256(FRAME_B) };
  const bidi = BIDI_READ(r3);

  const checks: Readonly<Record<string, Truth>> = {
    FRAME_A: IS(/^\[ONLY\]\s[\s\S]*?^\[fi\]\s*$/m.test(FRAME_A)),
    FRAME_B: IS(/^APPEND\[ONLY\]\s[\s\S]*?^% \[fi\]\s*$/m.test(FRAME_B)),
    SHARED_RETURN: IS(FRAME_A.split("\n").includes(RETURN_LINE) && FRAME_B.split("\n").includes(RETURN_LINE)),
    MSG_ROUNDTRIP: IS(SAME(MSG_READ(r1), msg)),
    TEL_FORWARD_BACKWARD: IS(SAME(r2.map(TEL_NAME), names) && r2.every((u) => new URL(u).href === u)),
    BIDI_TURN: IS(SAME(bidi.f, FORWARD) && SAME(bidi.b, backward) && SAME(TURN(bidi.b), FORWARD)),
    BIDI_ENDS: IS(bidi.f[0]?.from === "FRAME_A" && bidi.f[bidi.f.length - 1]?.to === "FRAME_B"),
    UNWEAVE_OF_WEAVE: IS(SAME([r1, r2, r3], [ch1, ch2, ch3])),
    RAW_MUTATION_F: IS(before.A === after.A && before.B === after.B),
    INVOLUTION: IS((["T", "F", "U"] as const).every((s) => UNZIG(UNZIG(s)) === s)),
  };

  const states = Object.values(checks);
  const pack = (p: (s: Truth) => boolean): string => states.map((s) => (p(s) ? "1" : "0")).join("");
  const and = NAND(...states);
  const ref = and === "T" ? ARTIFACT.RETURN : ARTIFACT.ELSE;

  console.log(strand.join("\n"));
  console.log(
    JSON.stringify(
      {
        FRAMES: { A: before.A, B: before.B },
        CHANNELS: { MSG: ch1.length, TEL: ch2.length, "תפר.bidi": ch3.length, STRAND: strand.length },
        CHECKS: checks,
        REG: {
          WIDTH: states.length,
          VALUE: pack((s) => s === "T"),
          VALIDITY: pack((s) => s !== "U"),
          UNKNOWN: pack((s) => s === "U"),
          NAND: and,
          NAND: NAND(...states),
        },
        FEEDBACK: { SYNTAX: and, ARTIFACT_VERIFIED: "U", DELIVERY: "U", REMOTE_SESSION: "U", JULIA_RUNTIME: "U" },
        POLICY: { RAW_MUTATION: "F", RENDER: "F", REENCODE: "F", NETWORK_ACCESS: "F", REMOTE_WRITE: "F", AUTO_APPROVAL: "F" },
        RETURN: ref,
      },
      null,
      2,
    ),
  );
  if (and !== "T") throw new Error("[STD.ERR] ASSERT = " + and + " ENABLE = F HOLD = T");
};

main();
