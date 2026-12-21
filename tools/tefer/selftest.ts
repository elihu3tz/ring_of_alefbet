import { inode } from "./inode.tsx";
import { answers, bits7, canon, makeFire, readBus, sendFire, sessionFor, EMPTY_TREE, type Repo } from "./tefer.bidi.ts";
// @ts-ignore node builtin, no @types/node here
import assert from "node:assert/strict";

// canon matches python json.dumps(sort_keys, compact, ensure_ascii=False)
assert.equal(canon({ b: 1, a: "א", c: [true, null] }), '{"a":"א","b":1,"c":[true,null]}');
assert.equal(bits7(inode, "א"), "0000000");
assert.equal(bits7(inode, "ת"), "U");                       // not in this inode
const s = sessionFor(inode, "א");
assert.ok(s !== "U" && s.id === "session_01Hk3Ns13n7UtGfoj6dNFRRL");   // newest
assert.equal(sessionFor(inode, "ב"), "U");
await assert.rejects(makeFire(inode, "inode", "x", "y", "1010101"));   // stack only via helper
await assert.rejects(makeFire(inode, "ת", "x", "y"));                   // U bits cannot fire

// fake GitHub: an in-memory object store + one ref, enforcing fast-forward
const objs = new Map<string, any>(); let head: string | null = null; let n = 0;
const fake: typeof fetch = async (url: any, init: any) => {
    const path = String(url).split("/repos/o/r")[1]; const body = init?.body ? JSON.parse(init.body) : {};
    const ok = (j: any, st = 200) => new Response(JSON.stringify(j), { status: st });
    if (init.method === "GET" && path === "/git/ref/heads/agents/bus")
        return head ? ok({ object: { sha: head } }) : new Response("{}", { status: 404 });
    if (init.method === "GET" && path.startsWith("/git/commits/")) return ok(objs.get(path.slice(13)));
    if (init.method === "POST" && path === "/git/commits") {
        const sha = (++n).toString(16).padStart(40, "0");
        objs.set(sha, { sha, message: body.message, tree: { sha: body.tree }, parents: body.parents.map((p: string) => ({ sha: p })) });
        return ok({ sha }, 201);
    }
    if (init.method === "POST" && path === "/git/refs") { head = body.sha; return ok({}, 201); }
    if (init.method === "PATCH" && path === "/git/refs/heads/agents/bus") {
        if (objs.get(body.sha).parents[0]?.sha !== head) return new Response("{}", { status: 422 });
        head = body.sha; return ok({});
    }
    return new Response("{}", { status: 500 });
};
const r: Repo = { owner: "o", repo: "r", token: "x", api: "http://fake", fetchImpl: fake };
assert.deepEqual(await readBus(r), []);                     // bus not opened yet
const f = await makeFire(inode, "א", "f1", "hello");
await sendFire(r, f);
let ev = await readBus(r);
assert.equal(ev.length, 1);
assert.equal(objs.get(head!).tree.sha, EMPTY_TREE);
assert.deepEqual(answers(inode, ev).map(a => a.state), ["U"]);
const echo = (from: string) => ({ proto: f.proto, type: "ECHO", id: "e" + from, utc: "", row: f.row,
    fire_id: f.id, fire: f.fire, bits: f.bits, from, echo: "", reply: from + " answers" });
assert.deepEqual(answers(inode, [...ev, echo("ב") as any]).map(a => a.state), ["U"]);   // not the addressee
const a = answers(inode, [...ev, echo("א") as any]);
assert.equal(a[0].state, "T"); assert.equal(a[0].reply, "א answers");
console.log("CANON=T; BITS7=T; SESSION_NEWEST=T; STACK_VIA_HELPER=T; U_BITS_REFUSED=T");
console.log("EMPTY_TREE=T; READ_EMPTY_BUS=T; ADDRESSEE_ONLY=T; LIVE_PUSH=NOT_RUN");
