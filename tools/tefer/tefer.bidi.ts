// תפר.bidi — the seam between the inode table and agents/bus, both ways.
// Mounted on launcher/frame.ts channel 3 (SEAM.BIDI): the seam is the
// repository's first commit, a2b1434, and every FIRE/ECHO is also written as
// frame.ts's own [BIDI] envelope (> forward hops, < the same hops turned).
// frame.ts is pinned in mount.json and only read, never changed.
//
//   out:  a letter in inode.tsx  ->  FIRE (an empty-tree commit on agents/bus)
//   in:   ECHO commits on agents/bus  ->  answers, matched back to the letter
//
// Same wire format as tools/gitbus.py (proto gram-fire-echo/v2): one event
// per commit, the event is the commit message, the tree is git's empty tree.
// Rules kept: append only, never force; only the addressee's ECHO counts;
// anything unknown is "U", never "F". תפר writes FIREs only, never ECHOs.
// The transport is GitHub's REST git-data API, so no clone and no Python.

import { inode, type Inode, type LetterInode, type SessionInode } from "./inode.tsx";

export const PROTO = "gram-fire-echo/v2" as const;
export const BUS = "agents/bus";
export const EMPTY_TREE = "4b825dc642cb6eb9a060e54bf8d69288fbee4904";
export const SELF = "תפר";  // declared before SEAM.BIDI uses it
const LETTERS = "א ב ג ד ה ו ז ח ט י כ ל מ נ ס ע פ צ ק ר ש ת".split(" ");
const STACK = ["environment", "inode", "not-inode", "helper", "main"];
const NODES = [...LETTERS, ...STACK];

export type K3 = "T" | "F" | "U";

// ---- SEAM.BIDI, the format of launcher/frame.ts channel 3 ---------------
export const SEAM = "a2b14344676bb86fc44dc9d7634d6e4be0b7f010";
export type Hop = Readonly<{ from: string; to: string }>;
export const TURN = (hops: readonly Hop[]): Hop[] =>
    [...hops].reverse().map(h => ({ from: h.to, to: h.from }));
export const BIDI_WRITE = (f: readonly Hop[], b: readonly Hop[]): string[] => [
    "[BIDI",
    ...f.map(h => `    > ${h.from} -> ${h.to}`),
    ...b.map(h => `    < ${h.from} -> ${h.to}`),
    "]",
];
export const BIDI_READ = (lines: readonly string[]): { f: Hop[]; b: Hop[] } => {
    const pick = (mark: string): Hop[] => lines
        .filter(l => l.startsWith(`    ${mark} `))
        .map(l => {
            const [from, to] = l.slice(6).split(" -> ");
            if (from === undefined || to === undefined) throw new Error(`BIDI: bad line ${l}`);
            return { from, to };
        });
    return { f: pick(">"), b: pick("<") };
};
// A FIRE crosses the seam: תפר -> SEAM -> letter; its ECHO comes back the turned way.
export const seamHops = (to: string): Hop[] =>
    [{ from: SELF, to: `SEAM:${SEAM}` }, { from: `SEAM:${SEAM}`, to }];
export const bidiOf = (to: string): string[] => {
    const f = seamHops(to);
    return BIDI_WRITE(f, TURN(f));
};

export type Fire = {
    proto: typeof PROTO; type: "FIRE"; id: string; utc: string;
    row: number; to: string; from: string; fire: string; bits: string; line: string;
};
export type Echo = {
    proto: typeof PROTO; type: "ECHO"; id: string; utc: string;
    row: number; fire_id: string; fire: string; bits: string; from: string;
    echo: string; reply?: string;
};
export type BusEvent = (Fire | Echo) & { _commit?: string };

export type Answer = {
    letter: string; fire_id: string; state: K3;      // T answered, U waiting
    reply: string; session: SessionInode | "U";
    bidi: string[];                                  // frame.ts channel-3 envelope
};

// ---- canonical JSON and ids: byte-identical to gitbus.py ----------------

// json.dumps(sort_keys=True, separators=(",", ":"), ensure_ascii=False)
export function canon(v: unknown): string {
    if (v === null || typeof v !== "object") return JSON.stringify(v);
    if (Array.isArray(v)) return "[" + v.map(canon).join(",") + "]";
    const o = v as Record<string, unknown>;
    return "{" + Object.keys(o).sort()
        .map(k => JSON.stringify(k) + ":" + canon(o[k])).join(",") + "}";
}

async function sha256hex(s: string): Promise<string> {
    const d = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(s));
    return [...new Uint8Array(d)].map(b => b.toString(16).padStart(2, "0")).join("");
}

// ---- inode side --------------------------------------------------------

export function letterOf(table: Inode, letter: string): LetterInode | undefined {
    return table.letters.find(l => l.letter === letter);
}

// The session a message for this letter should reach: the most recently
// updated one. None listed -> "U" (the seam still writes the FIRE; it just
// cannot name a reader).
export function sessionFor(table: Inode, letter: string): SessionInode | "U" {
    const s = letterOf(table, letter)?.sessions ?? [];
    if (!s.length) return "U";
    return [...s].sort((a, b) => b.updated_utc.localeCompare(a.updated_utc))[0];
}

// 7-bit ring id: letter code minus 0xE0 (ring-ids.yml, KEY-01)
export function bits7(table: Inode, letter: string): string {
    const l = letterOf(table, letter);
    if (!l) return "U";
    const v = parseInt(l.letter_code.hex, 16) - 0xE0;
    return v >= 0 && v < 128 ? v.toString(2).padStart(7, "0") : "U";
}

// ---- out: FIRE ----------------------------------------------------------

export async function makeFire(table: Inode, to: string, fire: string,
                               line: string, bits?: string): Promise<Fire> {
    if (!NODES.includes(to)) throw new Error("to: not a ring letter or stack role");
    if (STACK.includes(to)) throw new Error("the stack is reached only through helper");
    const b = bits ?? bits7(table, to);
    if (!/^[01]{2,63}$/.test(b)) throw new Error("bits: 2..63 of 0/1 (U cannot be fired)");
    const body = { proto: PROTO, type: "FIRE" as const, row: 2 + NODES.indexOf(to),
                   to, from: SELF, fire: fire.trim(), bits: b, line: line.trim() };
    const id = (await sha256hex(canon(body))).slice(0, 16);
    return { ...body, id, utc: new Date().toISOString() };
}

// ---- in: ECHO -> answers ------------------------------------------------

// Same projection as gitbus.py: a later FIRE on a row replaces the earlier
// one; an ECHO counts only if it answers the current FIRE, with the same
// fire/bits, and comes from the addressee.
export function answers(table: Inode, events: readonly BusEvent[]): Answer[] {
    const fires = new Map<number, Fire>();
    const echoes = new Map<string, Echo>();
    for (const e of events) {
        if (e.proto !== PROTO) continue;
        if (e.type === "FIRE") { fires.set(e.row, e); continue; }
        const f = fires.get(e.row);
        if (!f || f.id !== e.fire_id || f.fire !== e.fire || f.bits !== e.bits) continue;
        if (e.from !== f.to) continue;
        if (!echoes.has(f.id)) echoes.set(f.id, e);
    }
    return [...fires.values()]
        .filter(f => f.from === SELF)
        .map(f => {
            const e = echoes.get(f.id);
            return { letter: f.to, fire_id: f.id, state: e ? "T" : "U",
                     reply: e?.reply ?? "", session: sessionFor(table, f.to),
                     bidi: bidiOf(f.to) };
        });
}

// ---- transport: GitHub git-data API (empty-tree commits) ---------------

export type Repo = { owner: string; repo: string; token: string;
                     api?: string; fetchImpl?: typeof fetch };

async function gh(r: Repo, method: string, path: string, body?: unknown) {
    const f = r.fetchImpl ?? fetch;
    const res = await f(`${r.api ?? "https://api.github.com"}/repos/${r.owner}/${r.repo}${path}`, {
        method,
        headers: { authorization: `Bearer ${r.token}`, accept: "application/vnd.github+json",
                   "content-type": "application/json" },
        body: body === undefined ? undefined : JSON.stringify(body),
    });
    if (res.status === 404) return null;
    if (!res.ok) throw new Error(`${method} ${path}: HTTP ${res.status}`);
    return res.json();
}

export async function readBus(r: Repo): Promise<BusEvent[]> {
    const ref = await gh(r, "GET", `/git/ref/heads/${BUS}`);
    if (!ref) return [];                                   // bus not opened yet
    const out: BusEvent[] = [];
    let sha: string | undefined = ref.object.sha;
    while (sha) {                                          // first-parent walk
        const c = await gh(r, "GET", `/git/commits/${sha}`);
        if (c.tree.sha === EMPTY_TREE) {
            try { out.push({ ...JSON.parse(c.message.trim()), _commit: sha }); } catch { /* foreign commit */ }
        }
        sha = c.parents[0]?.sha;
    }
    return out.reverse();                                  // oldest first
}

// Append one FIRE; on a race (someone appended first) re-read and retry.
// Never force. A 403 stops at once: it is missing authorization, not a race.
export async function sendFire(r: Repo, fire: Fire, tries = 8): Promise<string> {
    for (let i = 0; i < tries; i++) {
        const ref = await gh(r, "GET", `/git/ref/heads/${BUS}`);
        const parents = ref ? [ref.object.sha] : [];
        const c = await gh(r, "POST", "/git/commits",
                           { message: canon(fire), tree: EMPTY_TREE, parents });
        try {
            if (ref) await gh(r, "PATCH", `/git/refs/heads/${BUS}`, { sha: c.sha, force: false });
            else await gh(r, "POST", "/git/refs", { ref: `refs/heads/${BUS}`, sha: c.sha });
            return c.sha;
        } catch (err) {
            if (String(err).includes("HTTP 403")) throw err;
            if (!String(err).includes("HTTP 422")) throw err;   // 422 = not a fast-forward
        }
    }
    throw new Error("push not verified; read the bus before retrying");
}

// ---- the seam, both ways ------------------------------------------------

export async function bidi(r: Repo, table: Inode = inode,
                           out: { to: string; fire: string; line: string }[] = []) {
    const sent: { to: string; commit: string; session: SessionInode | "U" }[] = [];
    for (const m of out) {
        const f = await makeFire(table, m.to, m.fire, m.line);
        sent.push({ to: m.to, commit: await sendFire(r, f), session: sessionFor(table, m.to) });
    }
    const got = answers(table, await readBus(r));
    for (const a of got)
        console.log(`CHNK|תפר|${a.letter}|bidi|${a.fire_id}|${a.state}|session=${a.session === "U" ? "U" : a.session.id}${a.reply ? "|reply=" + a.reply : ""}`);
    return { sent, answers: got };
}
