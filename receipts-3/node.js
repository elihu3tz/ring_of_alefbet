// node.js <github-receipts.json> <gitnote> <out>: Node.js side, ident=2. The normal form of receipts-3/README, written to <out>. exit 0 read, 125 a side is short.
const fs = require('fs'), [a, b, out] = process.argv.slice(2);
const C = ['sha', 'date', 'msg'], R = ['databaseId', 'status', 'conclusion', 'createdAt', 'displayTitle'];
const read = f => {
  const o = fs.readFileSync(f, 'utf8').match(/\{[^{}]*\}/g);
  const pick = K => o.filter(x => new RegExp(`"${K[0]}"\\s*:`).test(x)).map(x => K.map(k => x.match(new RegExp(`"${k}"\\s*:\\s*("[^"]*"|null|[0-9]+)`))[1].replace(/^"|"$/g, '')));
  return [pick(C), pick(R)];
};
const [ca, ra] = read(a), [cb, rb] = read(b), L = [];
for (const [s, c, r] of [['file', ca, ra], ['gitnote', cb, rb]]) { c.forEach(x => L.push([s, 'commit', ...x].join('|'))); r.forEach(x => L.push([s, 'run', ...x].join('|'))); }
const same = (x, y, f) => x.filter((v, i) => y[i] && f(v) === f(y[i])).length;
L.push(`commits|${same(ca, cb, x => x.join('|'))}/${ca.length}`, `run ids|${same(ra, rb, x => x[0])}/${ra.length}`);
ra.forEach((x, i) => R.forEach((k, j) => { if (rb[i] && x[j] !== rb[i][j]) L.push(`run ${x[0]}|${k}|file=${x[j]}|gitnote=${rb[i][j]}`); }));
fs.writeFileSync(out, L.join('\n') + '\n');
console.log(`CHNK|Node.js|ident=2|${process.version}|lines=${L.length}|sha256=${require('crypto').createHash('sha256').update(fs.readFileSync(out)).digest('hex')}`);
process.exit([ca, cb, ra, rb].every(x => x.length === 10) ? 0 : 125);
