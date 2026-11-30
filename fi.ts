// fi.ts — fi closes the frame. It reads rows of (what was expected, what came back) and gives one T / F / U.
//   a row is T when what came back is what was expected, F when it is something else, U when nothing came back
//   fi is F if any row is F; else U if any row is U; else T. U is never turned into F.
// Run: node --experimental-strip-types fi.ts
type Truth = "T" | "F" | "U";
type Row = { name: string; expected: string; got: string | null };

const not = (v: Truth): Truth => {
  if (v === "T") { return "F"; }
  else if (v === "F") { return "T"; }
  else { return "U"; }
};

const row = (r: Row): Truth => {
  if (r.got === null) { return "U"; }
  else if (r.got === r.expected) { return "T"; }
  else { return "F"; }
};

const fi = (rows: Row[]): { state: Truth; T: number; F: number; U: number; line: string } => {
  const n = { T: 0, F: 0, U: 0 };
  for (const r of rows) { n[row(r)] += 1; }
  let state: Truth;
  if (n.F > 0) { state = "F"; }
  else if (n.U > 0) { state = "U"; }
  else { state = "T"; }
  return { state, ...n, line: "[fi] " + state + " | T " + n.T + " F " + n.F + " U " + n.U };
};

// expected: from the copy nasm packed (wrap 7cbf690). got: from recovered.cells.
const ROWS: Row[] = [
  { name: "mount", expected: "available", got: "requested mount unavailable" },
  { name: "sha256 run.mjs", expected: "0b8c8ce65f305709d2662844737e818afe6e3ebeea0bcb90555804c7535d9078", got: "0b8c8ce65f305709d2662844737e818afe6e3ebeea0bcb90555804c7535d9078" },
  { name: "sha256 sha2-bithop.gpdot", expected: "0fc661d43a18bd976b0ed0b216966a8c6f22444be51cbc4438f1a43d8ca25755", got: "0fc661d43a18bd976b0ed0b216966a8c6f22444be51cbc4438f1a43d8ca25755" },
  { name: "bithop.go 120 first line", expected: "func (h Hop) label(c Channel) string {", got: "func (h Hop) label(c Channel) string {" },
  { name: "bithop.go 380 last line", expected: "_, _, err = repo.KEEP(b, body) // no parent: would overwrite the keep", got: "_, _, err = repo.KEEP(b, body) // no parent: would overwrite the keep" },
  { name: "bithop.go 120-380 sha256", expected: "69dac9c62ec486be5cdcd4ba1cfaa15812f4493df75eeea8bde636cc8375d0c3", got: null },
  { name: "trafficlight.ts tail first line", expected: "const ADD", got: "const ADD" },
  { name: "trafficlight.ts tail last line", expected: "06 LIGHT", got: "06 LIGHT" },
  { name: "trafficlight.ts tail 25 sha256", expected: "071325ba470c0a0d0b3c77045ab0685af939953dbc3112498fd875c39b813037", got: null },
  { name: "go version", expected: "go version go1.24.7 linux/amd64", got: "go version go1.24.7 linux/amd64" },
  { name: "go answered once", expected: "one line", got: "two lines: 'Go: Unknown option: version' came first" },
  { name: "go run bithop.go there", expected: "RETURN      : T | GIT_PUSH NOT_EXECUTED", got: null },
];

for (const r of ROWS) { console.log(row(r), "|", r.name); }
const end = fi(ROWS);
console.log(end.line);

// fi on its own negation: the same rows with the two F rows taken out must not be F; with one T row broken it must be F
const noF = ROWS.filter(r => row(r) !== "F");
const broken = noF.map((r, i) => i === 0 ? { ...r, got: "x" } : r);
console.log("[fi] without the F rows:", fi(noF).state, "| with one row broken:", fi(broken).state, "| not(T)=" + not("T"), "not(U)=" + not("U"));
