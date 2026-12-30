// lsb.js <frame>: Node.js side, ident=2. Reads by the LSB only and hands the bytes on. exit 125 = the overlap breaks.
const fs = require('fs'), f = fs.readFileSync(process.argv[2]), n = f.length;
const c = Buffer.from(f.map(b => b >> 1));
const bad = f.filter((b, i) => (b & 1) !== (c[(i + 1) % n] & 1)).length;
if (bad) { console.error(`overlap broken ${bad}/${n}`); process.exit(125); }
process.stdout.write(c);
