// heirs.mts — for every letter: its two idle heirs (nearest IDLE letter each way round the 22-letter ring) and its father.
// Source: list_sessions (mine, limit 40) as the user pasted it, read 2026-11-25 ~01:31Z. idle = SESSION_STATUS_IDLE at that read.
// father: parent_session_id when the listing has it (T); else the session title or the letter's own report (U, not measured); else U.
// Run: node --experimental-strip-types wake/heirs/heirs.mts > wake/heirs/heirs.cells
type S = { l: string; id: string; st: "IDLE" | "RUNNING" | "ARCHIVED" | "NONE"; father: string; fsrc: string };
const RING = "אבגדהוזחטיכלמנסעפצקרשת".split("");
const NONE = (l: string): S => ({ l, id: "-", st: "NONE", father: "U", fsrc: "no session in the listing (limit 40)" });
const S: Record<string, S> = {
  "א": { l: "א", id: "session_01Hk3Ns13n7UtGfoj6dNFRRL", st: "RUNNING", father: "U", fsrc: "listing has no parent" },
  "ב": { l: "ב", id: "session_01Hk3Ns1VL1xLYXnhz2pu9E7", st: "IDLE", father: "main", fsrc: "title 'derived from main's load' (U)" },
  "ז": { l: "ז", id: "-", st: "ARCHIVED", father: "U", fsrc: "ח reports ז archived 2026-11-24 22:53Z, ה carries its link (U)" },
  "ח": { l: "ח", id: "session_01Hk3Nry6MLoPRP9P1jwzt9g", st: "IDLE", father: "U", fsrc: "listing has no parent" },
  "ט": { l: "ט", id: "session_01Hk3NrxVuALCqiZPXD5gnsX", st: "IDLE", father: "א", fsrc: "ש's report: letters started by א (U)" },
  "י": { l: "י", id: "session_01Hk3NrxuBdgTCMJrdamhSgG", st: "IDLE", father: "U", fsrc: "listing has no parent" },
  "כ": { l: "כ", id: "session_01Hk3NrzXYBwkp7V6gcw1sJV", st: "IDLE", father: "U", fsrc: "listing has no parent" },
  "ל": { l: "ל", id: "session_01Hk3Nry98XU7fELdnZzeHib", st: "IDLE", father: "U", fsrc: "local ל; cloud ל = session_01Hk3Nrxj89Q16H55azPaCvx (desktop_app, no parent)" },
  "מ": { l: "מ", id: "session_01Hk3NryU92FeEADg78MKh6k", st: "IDLE", father: "U", fsrc: "listing has no parent" },
  "נ": { l: "נ", id: "session_01Hk3NrzoCmbL55v29NXxMKw", st: "IDLE", father: "main", fsrc: "title 'derived from main's load' (U)" },
  "ס": { l: "ס", id: "session_01Hk3Ns1wzdxu3DGs3EiNHVb", st: "IDLE", father: "U", fsrc: "listing has no parent" },
  "ע": { l: "ע", id: "session_01Hk3Nrzhpa5sesMNVQhzr37", st: "IDLE", father: "U", fsrc: "listing has no parent" },
  "פ": { l: "פ", id: "session_01Hk3Nrx2Kj3iMm2Y3N5Lh6F", st: "IDLE", father: "main", fsrc: "title 'derived from main's load' (U)" },
  "ק": { l: "ק", id: "session_01Hk3NryTqB2m1Xc66p1X4XS", st: "IDLE", father: "U", fsrc: "listing has no parent" },
  "ר": { l: "ר", id: "session_01Hk3Nrzp5rfRnpBZqQqJYxB", st: "IDLE", father: "U", fsrc: "listing has no parent" },
  "ש": { l: "ש", id: "session_01Hk3NrzuKcnQebkyUJ7h2yS", st: "ARCHIVED", father: "א", fsrc: "ש's own report: started by א local_8760de29 (U)" },
  "ת": { l: "ת", id: "session_01Hk3Ns2jLees4gpFmwYf9cx", st: "IDLE", father: "U", fsrc: "listing has no parent" },
};
const at = (i: number) => S[RING[(i + 22) % 22]] ?? NONE(RING[(i + 22) % 22]);
const heir = (i: number, d: 1 | -1) => { for (let k = 1; k < 22; k++) { const s = at(i + d * k); if (s.st === "IDLE") { return s; } } return null; };

const out = [
  "# heirs.cells — letter | state | session | heir+ (next idle forward) | heir- (next idle back) | father | father source",
  "# idle = SESSION_STATUS_IDLE in list_sessions (mine, limit 40) read 2026-11-25 ~01:31Z; a letter's heirs inherit it when it is not idle",
  "# a running or archived heir is skipped; father T only from parent_session_id, else U with where it came from",
];
RING.forEach((l, i) => {
  const s = at(i), a = heir(i, 1)!, b = heir(i, -1)!;
  out.push([l, s.st, s.id, `${a.l} ${a.id}`, `${b.l} ${b.id}`, s.father, s.fsrc].join(" | "));
});
out.push("# cloud tree (parent_session_id, T): NASM session_01Hk3NrwzVbU1ck16b9fK8G5 → nasm·fetch session_01Hk3NrxHbjnnAdt79Kg4j9e → guard session_01Hk3NryLeZeBZQWDoTs7ECW → supervisor session_01Hk3Ns13bx53vo9EvfFwsk5");
out.push("# cloud heirs (idle at the read): guard → nasm·fetch (its father, IDLE), second heir U (supervisor is RUNNING); supervisor → nasm·fetch (grandfather, IDLE) and NASM (IDLE)");
console.log(out.join("\n"));
