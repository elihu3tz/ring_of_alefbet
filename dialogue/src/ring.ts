// ring.ts — the ring, its parents, hold by parents, and GitHub checks as truth.
import type { Truth } from "./bit.ts";
import { feedback } from "./bit.ts";

export const RING = [..."אבגדהוזחטיכלמנסעפצקרשת"] as const;
export const PARENTS: Record<string, readonly string[]> = {
  "א": ["main"], "ב": ["א"], "ג": ["א", "ב"], "ד": ["ב", "ג"], "tmp": ["א"], "n": ["א"], "tn": ["tmp", "n"],
  "ה": ["main", "ד"], "ז": ["main", "ה"], "ו": ["ה", "ז"], "ח": ["ז"], "ט": ["ח"], "י": ["ט"], "כ": ["י"],
  "ל": ["כ"], "מ": ["ל"], "נ": ["מ"], "ס": ["נ"], "ע": ["ס"], "פ": ["ע"], "צ": ["פ"], "ק": ["צ"],
  "ר": ["ק"], "ש": ["ר"], "ת": ["ש"],
};
export function holdByParents(to: string, present: ReadonlySet<string>): string[] | "deliver" {
  return present.has(to) ? "deliver" : (PARENTS[to] ?? []).filter(p => present.has(p));
}
// A GitHub check conclusion as truth: success = T, failure = F, anything else (running, skipped, cancelled) = U.
export function checkTruth(conclusion: string | null): Truth {
  return conclusion === "success" ? "T" : conclusion === "failure" ? "F" : "U";
}
export const ringFeedback = (inbox: string | null, ringCheck: string | null): Truth =>
  feedback(checkTruth(inbox), checkTruth(ringCheck));
