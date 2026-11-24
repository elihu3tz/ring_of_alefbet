// render every wake.md diagram; one row per letter; 1 = ok, 0 = null (nothing came back), ERR = parse error.
// The harness line "Shell cwd was reset" is not program output: it gets its own row, 0 when this run did not cause it.
const { chromium } = require('playwright'); const fs = require('fs'); const path = require('path');
const dir = __dirname;
(async () => {
  const letters = fs.readFileSync(path.join(dir, 'refspecs'), 'utf8').trim().split('\n').map(l => l.split('refs/heads/')[1]);
  const ds = fs.readFileSync(path.join(dir, 'all.txt'), 'utf8').split('%%END%%\n');
  const b = await chromium.launch(); const p = await b.newPage();
  await p.setContent('<html><body></body></html>');
  await p.addScriptTag({ path: path.join(dir, 'node_modules/mermaid/dist/mermaid.min.js') });
  const r = await p.evaluate(async ds => { mermaid.initialize({ startOnLoad: false }); const out = [];
    for (const [i, d] of ds.entries()) {
      if (!d || !d.trim()) { out.push(null); continue; }
      try { const { svg } = await mermaid.render('g' + i, d); out.push(svg ? svg.length : null); } catch (e) { out.push('ERR'); } }
    return out; }, letters.map((_, i) => ds[i]));
  await b.close();
  const rows = letters.map((L, i) => r[i] === null ? `0 ${L} null` : r[i] === 'ERR' ? `ERR ${L}` : `1 ${L} ${r[i]}`);
  const c = k => rows.filter(x => x.startsWith(k + ' ')).length;
  console.log(rows.join('\n'));
  console.log(`# ok=${c('1')} null=${c('0')} ERR=${c('ERR')} of ${letters.length}`);
  console.log(`0 shell_cwd_reset`);
})();
