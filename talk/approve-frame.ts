// approve-frame.ts: the owner's rule, verbatim:
// "מאשר ברגע שיהיה בטוח שהroot הוא elihu3tz והסביבה els והקוד CHNK במקום claude code"
// APPROVE = root ∧ env ∧ code, in K3 (T/F/U). An unknown stays U; it is never F, and never T.

export type K3 = "T" | "F" | "U";
declare const process: { argv: string[] };

export interface Frame {
  root?: string;           // owner/root of the agent, from honeycomb.cells
  envId?: string;          // environment_id of the session
  envName?: string;        // its name (.els)
  commits?: string[];      // full commit messages written by the agent
  messages?: string[];     // messages the agent sends
}

const ROOT = "elihu3tz";
const ENV_NAME = ".els";
const ENV_ID = "env_01XNK9fGD7LSi6fTtjKqzGW9";
const CLAUDE_MARKS = [/Co-Authored-By:\s*Claude/i, /Claude-Session:/i, /Generated with \[Claude Code\]/i];
const CHNK_LINE = /^CHNK\|[^|\n]+\|[^|\n]+\|/;

export function and3(...xs: K3[]): K3 {
  if (xs.includes("F")) return "F";
  if (xs.includes("U")) return "U";
  return "T";
}

export function checkRoot(f: Frame): K3 {
  if (f.root === undefined) return "U";
  return f.root.replace(/^@/, "") === ROOT ? "T" : "F";
}

export function checkEnv(f: Frame): K3 {
  if (f.envId === undefined && f.envName === undefined) return "U";
  if (f.envId !== undefined && f.envId !== ENV_ID) return "F";
  if (f.envName !== undefined && f.envName !== ENV_NAME) return "F";
  return "T";
}

// "הקוד CHNK במקום claude code": every line it sends is CHNK, and no commit carries a Claude mark.
export function checkCode(f: Frame): K3 {
  if (f.commits === undefined && f.messages === undefined) return "U";
  for (const c of f.commits ?? []) if (CLAUDE_MARKS.some((m) => m.test(c))) return "F";
  for (const m of f.messages ?? [])
    for (const line of m.split("\n").filter((l) => l.trim() !== ""))
      if (!CHNK_LINE.test(line)) return "F";
  return "T";
}

export function approve(f: Frame): { root: K3; env: K3; code: K3; approve: K3; chnk: string } {
  const root = checkRoot(f), env = checkEnv(f), code = checkCode(f);
  const a = and3(root, env, code);
  return {
    root, env, code, approve: a,
    chnk: `CHNK|owner|honeycomb|approve|UHS-02|${a}|root=${root}|env=${env}|code=${code}|src=approve-frame.ts`,
  };
}

// The frame of honeycomb as checked on 2026-12-22 (session_01Hk3NrzUNSkBZfN9tDMVT4F).
if (import.meta.url === `file://${process.argv[1]}`) {
  const now: Frame = {
    root: "@elihu3tz",
    envId: ENV_ID,
    envName: ENV_NAME,
    commits: [
      "EXP710 honeycomb: axes.cells with empty rows (232, 4, 25, 10), all U\n\nCo-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>\nClaude-Session: https://claude.ai/code/session_01Hk3NrzUNSkBZfN9tDMVT4F",
    ],
    messages: ["CHNK|honeycomb|ל|up|EXP710|T|axes.cells=4d01735|cells_read=1"],
  };
  const fixed: Frame = { ...now, commits: ["CHNK|honeycomb|all|commit|EXP710|T|next commit, no trailer"] };
  console.log("now:  ", approve(now).chnk);
  console.log("fixed:", approve(fixed).chnk);
  console.log("blank:", approve({}).chnk);
}
