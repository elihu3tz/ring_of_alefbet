// zctx.ts — compress an agent's reply (the part of its context that reaches us) with zlib, check the round trip,
// and give a CHNK line for it. This compresses the text we receive; it does not change the other session's own context.
// CLI: node --experimental-strip-types src/zctx.ts <letter> <reply.txt> [out-dir]
import { deflateSync, inflateSync, crc32 } from "node:zlib";
import { readFileSync, writeFileSync, mkdirSync } from "node:fs";
import { createHash } from "node:crypto";
import { chnk } from "./chnk.ts";
import { telReg } from "./registry.ts";

export function zctx(from: string, text: string) {
  const raw = new TextEncoder().encode(text);
  const z = deflateSync(raw, { level: 9 });
  const back = inflateSync(z);
  const roundtrip = back.length === raw.length && back.every((b, i) => b === raw[i]);
  const sha8 = createHash("sha256").update(raw).digest("hex").slice(0, 8);
  const crc = (crc32(raw) >>> 0).toString(16).toUpperCase().padStart(8, "0");
  return {
    from, raw: raw.length, z: z.length, ratio: raw.length ? z.length / raw.length : 0, sha8, crc, roundtrip, bytes: z,
    line: chnk(from, "zctx", "zlib", `raw=${raw.length} z=${z.length} crc=${crc} sha8=${sha8} roundtrip=${roundtrip ? "T" : "F"}`),
    tel: telReg(from, "PACK", roundtrip ? "T" : "F"),
  };
}

if (process.argv[1]?.endsWith("zctx.ts") && process.argv.length >= 4) {
  const [from, file, dir = "ctx"] = process.argv.slice(2);
  const r = zctx(from, readFileSync(file, "utf8"));
  mkdirSync(dir, { recursive: true });
  writeFileSync(`${dir}/${from}.${r.sha8}.z`, r.bytes);
  console.log(r.line);
  console.log(r.tel);
}
