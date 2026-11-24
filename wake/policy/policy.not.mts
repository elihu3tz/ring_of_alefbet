// policy.not.mts — POLICY and NOT(POLICY), fully equivalent: each says the same facts, NOT twice gives POLICY back.
// Rule: a field X = v becomes NOT_X = ¬v, so "RAW_MUTATION = false" and "NOT_RAW_MUTATION = true" are the same fact.
//   boolean      ¬true = false, ¬false = true
//   "U"          ¬U = U (Kleene: unknown stays unknown, never turned into F)
//   binary enum  ¬v = the other value of its pair (OPAQUE ↔ TRANSPARENT, SINGLE ↔ MULTI, ...)
//   any other    ¬v = { NE: v, IS: false }: "X ≠ v" is false, which is "X = v"
//   NOT_NOT_X    → X (the prefix cancels)

export const POLICY = Object.freeze({
  OWNER: "elihu3tz",
  REPOSITORY: "ring-of-alefbet",
  ROOT: "src[u8[]]",
  ROOT_EQ_SRC: true,
  PERMISSIONS: Object.freeze({ OWNER: true, ROOT: true, AUTO_APPROVAL: false, RAW_MUTATION: false }),
  EXPORT: Object.freeze({
    TRIGGER: "SRC_PASTED", PRIORITY: "EXPORT_FIRST", ENVELOPE: "SINGLE", FILE_COUNT: 1, COMPLETE_SOURCE: true,
    MODE: "OPAQUE", TRUNCATE: false, DEDUPLICATE: false, SPLIT: false,
  }),
  VERIFICATION: Object.freeze({
    RESPONSIBILITY: "ASSISTANT", MEASUREMENT: "ASSISTANT", BLOCK_EXPORT: false, APPEND_TO_SOURCE: false, UNVERIFIED: "U",
  }),
});

// binary domains: each value has exactly one complement, so ¬ is an involution
export const PAIRS: Record<string, string> = {
  OPAQUE: "TRANSPARENT", SINGLE: "MULTI", EXPORT_FIRST: "EXPORT_LAST",
  ASSISTANT: "USER", SRC_PASTED: "SRC_NOT_PASTED",
};
for (const [a, b] of Object.entries({ ...PAIRS })) { PAIRS[b] = a; }

type V = unknown;
const isNe = (v: V): v is { NE: V; IS: false } => typeof v === "object" && v !== null && "NE" in v && (v as { IS: unknown }).IS === false;
const isTree = (v: V): v is Record<string, V> => typeof v === "object" && v !== null && !isNe(v);

function notValue(v: V): V {
  if (typeof v === "boolean") { return !v; }
  if (v === "U") { return "U"; }
  if (typeof v === "string" && v in PAIRS) { return PAIRS[v]; }
  if (isNe(v)) { return v.NE; }                       // ¬(X ≠ v is false) = (X = v)
  if (isTree(v)) { return NOT(v); }
  return { NE: v, IS: false };
}
const notKey = (k: string) => (k.startsWith("NOT_") ? k.slice(4) : "NOT_" + k);

export function NOT(o: Record<string, V>): Record<string, V> {
  const out: Record<string, V> = {};
  for (const [k, v] of Object.entries(o)) { out[notKey(k)] = notValue(v); }
  return Object.freeze(out);
}
export const NOT_POLICY = NOT(POLICY as Record<string, V>);

// truth of one field, read from either form: both must agree
export function holds(o: Record<string, V>, path: string[]): V {
  // a NOT_ on a group only names it; the negation is counted at the leaf, where the value was negated
  let cur: V = o, negated = false;
  for (const [i, p] of path.entries()) {
    const t = cur as Record<string, V>, leaf = i === path.length - 1;
    if (p in t) { cur = t[p]; negated = false; } else if (notKey(p) in t) { cur = t[notKey(p)]; negated = leaf; } else { return undefined; }
  }
  return negated ? notValue(cur) : cur;
}

// ── checks ───────────────────────────────────────────────────────────────────
const eq = (a: V, b: V) => JSON.stringify(a) === JSON.stringify(b);
const ok = (c: boolean, w: string) => { if (!c) { throw new Error("FAIL " + w); } };
const paths: string[][] = [];
const walk = (o: Record<string, V>, p: string[]) => { for (const [k, v] of Object.entries(o)) { isTree(v) ? walk(v, [...p, k]) : paths.push([...p, k]); } };
walk(POLICY as Record<string, V>, []);
ok(eq(NOT(NOT_POLICY), POLICY), "NOT(NOT(POLICY)) = POLICY");
for (const p of paths) { ok(eq(holds(NOT_POLICY, p), holds(POLICY as Record<string, V>, p)), "same fact: " + p.join(".")); }
ok(holds(NOT_POLICY, ["VERIFICATION", "UNVERIFIED"]) === "U" && (NOT_POLICY.NOT_VERIFICATION as Record<string, V>).NOT_UNVERIFIED === "U", "U stays U");
ok((NOT_POLICY.NOT_PERMISSIONS as Record<string, V>).NOT_RAW_MUTATION === true, "RAW_MUTATION false ⇔ NOT_RAW_MUTATION true");
console.log(`fields ${paths.length}, NOT(NOT(P)) = P: T, every field the same fact in both forms: T`);
console.log(JSON.stringify(NOT_POLICY, null, 2));
