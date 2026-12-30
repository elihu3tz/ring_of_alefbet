// base.js 64 <text> <out>: Node.js, the Ubuntu side, base 64. base.js text <in> <out>: from R's file, base 15 in its ymlc envelope or bare base 16, back to the text.
const fs = require('fs'), [how, a, out] = process.argv.slice(2), b = fs.readFileSync(a);
if (how === '64') { fs.writeFileSync(out, b.toString('base64')); process.exit(0); }
const t = b.toString(), y = t.startsWith('.WRITING: YMLC\n'), d = (y ? t.slice(t.indexOf('\nDATA: |\n') + 9, t.indexOf('\n.END: YMLC')) : t).replace(/\s/g, '');
let m;
if (y) { // 13 digits hold 6 bytes
  const n = +t.match(/\nBYTES: (\d+)\n/)[1], p = [];
  for (let i = 0; i < d.length; i += 13) { const v = parseInt(d.slice(i, i + 13), 15); if (!(v < 2 ** 48)) process.exit(125); p.push(Buffer.from(v.toString(16).padStart(12, '0'), 'hex')); }
  m = Buffer.concat(p).subarray(0, n);
} else m = Buffer.from(d, 'hex');
if (m[0] !== 0x73 || m.readUInt32LE(1) !== m.length - 5) process.exit(125); // marshal: s, the length, the bytes
fs.writeFileSync(out, m.subarray(5));
