// mount.test.ts — checks that תפר.bidi speaks frame.ts's channel 3 exactly.
// Runs the real launcher/frame.ts (pinned in mount.json), takes its "3|"
// strand lines, and compares them with BIDI_WRITE on the same hops.
import { BIDI_READ, BIDI_WRITE, SEAM, TURN, bidiOf } from "./tefer.bidi.ts";
// @ts-ignore node builtins, no @types/node here
import { execFileSync } from "node:child_process";
// @ts-ignore
import { createHash } from "node:crypto";
// @ts-ignore
import { readFileSync } from "node:fs";
// @ts-ignore
import assert from "node:assert/strict";
declare const process: { execPath: string; argv: string[] };

// argv[2] = the repository root (run.sh passes it), so this works compiled or not
const root = process.argv[2] ?? new URL("../../", import.meta.url).pathname;

const mount = JSON.parse(readFileSync(root + "/tools/tefer/mount.json", "utf8"));
const framePath = new URL("file://" + root + "/" + mount.path);
const bytes = readFileSync(framePath);
assert.equal(createHash("sha256").update(bytes).digest("hex"), mount.sha256, "frame.ts is not the pinned one");
const src = bytes.toString("utf8");
assert.ok(src.includes(`const SEAM = "${SEAM}";`), "SEAM differs from frame.ts");
assert.equal(SEAM, mount.seam);

const out: string = execFileSync(process.execPath, ["--experimental-strip-types", "--no-warnings",
                                 framePath.pathname], { encoding: "utf8" });
const ch3 = out.split("\n").filter(l => l.startsWith("3|")).map(l => l.slice(2));
const FORWARD = [{ from: "FRAME_A", to: `SEAM:${SEAM}` }, { from: `SEAM:${SEAM}`, to: "FRAME_B" }];
assert.deepEqual(ch3, BIDI_WRITE(FORWARD, TURN(FORWARD)), "channel 3 format differs");
const r = BIDI_READ(ch3);
assert.deepEqual(TURN(r.b), r.f);
const mine = BIDI_READ(bidiOf("א"));
assert.equal(mine.f[0].from, "תפר"); assert.equal(mine.f.at(-1)!.to, "א");
assert.deepEqual(TURN(mine.b), mine.f);
console.log("MOUNT_PIN=T (sha256 " + mount.sha256.slice(0, 8) + "); SEAM=T; CH3_FORMAT=T; BIDI_TURN=T; FRAME_TS_UNCHANGED=T");
