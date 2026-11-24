// render.cjs — draw ctx.data.json as one picture (ctx.png) with Chromium; the page is also kept as ctx.html.
const { chromium } = require("playwright");
const fs = require("fs"), path = require("path");
const dir = __dirname, data = JSON.parse(fs.readFileSync(path.join(dir, "ctx.data.json"), "utf8"));

const html = `<!doctype html><meta charset="utf-8"><title>CTX register</title>
<style>
:root{--bg:#0b0f17;--panel:#111827;--ink:#e5e7eb;--dim:#9ca3af;--t:#3b9e6f;--f:#dc5454;--u:#9ca3af;--base:#BEBBDE;--zero:#141a3a}
body{margin:0;background:var(--bg);color:var(--ink);font:13px/1.4 ui-sans-serif,system-ui,sans-serif}
.wrap{display:grid;grid-template-columns:repeat(3,1fr);gap:14px;padding:16px;width:1320px}
.p{background:var(--panel);border-radius:10px;padding:12px}
h2{margin:0 0 8px;font-size:14px;font-weight:600} .s{color:var(--dim);font-size:12px} canvas{display:block}
table{border-collapse:collapse;font-size:12px} td{padding:2px 6px} .ok{color:#86efac} .no{color:#fca5a5}
</style>
<div class="wrap">
 <div class="p"><h2>REG · raw → rewired (F→T)</h2><canvas id="heat" width="400" height="430"></canvas>
  <div class="s">raw = the import-is-kit clause of each row (held 001, no 010, yes 011) · rewired = #REPORTED_REGISTER 111</div></div>
 <div class="p"><h2>NAND · ¬(raw ∧ rewired)</h2><canvas id="venn" width="400" height="290"></canvas>
  <div class="s">the white lens is raw ∧ rewired; everything red is the NAND</div>
  <h2 style="margin-top:12px">checks against the repo</h2><table id="chk"></table></div>
 <div class="p"><h2>RADIAL DISK · #BEBBDE · MOD π</h2><canvas id="disk" width="400" height="230"></canvas>
  <div class="s">184 frame bytes (23 × 8, CTX order) · m = b mod 128 → θ′ = π·m/128 · ring = P₁ (bit 7) · lightness = parity(m)</div>
  <h2 style="margin-top:10px">byte map 16 × 16</h2><canvas id="map" width="400" height="260"></canvas>
  <div class="s">184 bytes coloured by mix128(m, P₁, P₂) on #BEBBDE · 72 empty cells = U</div></div>
 <div class="p" style="grid-column:span 3"><h2>the same CTX as JSON · BSON · JS</h2><canvas id="fmt" width="1290" height="300"></canvas>
  <div class="s">every bit of each encoding, 96 per row · lit = 1 (T) · dark = 0 (F) · grey = the bits of a value that is exactly "U"</div></div>
</div>
<script>
const D=${JSON.stringify(data)};
const C={t:"#3b9e6f",f:"#dc5454",u:"#9ca3af",base:[190,187,222],zero:"#141a3a",ink:"#e5e7eb",dim:"#9ca3af"};
// heat
{const c=heat.getContext("2d"),cw=40,ch=17,x0=40,y0=24;c.font="11px sans-serif";c.fillStyle=C.dim;c.fillText("raw",x0+40,14);c.fillText("rewired",x0+190,14);
 D.grid.forEach((g,r)=>{c.fillStyle=C.ink;c.textAlign="right";c.fillText(g.L,x0-8,y0+r*ch+12);c.textAlign="left";
  [g.raw,g.rewired].forEach((s,k)=>[...s].forEach((b,i)=>{const x=x0+k*150+i*cw,y=y0+r*ch;c.fillStyle=b==="1"?C.t:b==="0"?C.f:C.u;c.fillRect(x,y,cw-2,ch-2);
   c.fillStyle="#fff";c.fillText(b==="1"?"T":b==="0"?"F":"U",x+cw/2-4,y+12);}));});
 c.fillStyle=C.dim;c.fillText("T "+D.rawT+"/69",x0+30,y0+23*ch+16);c.fillText("T 69/69",x0+180,y0+23*ch+16);}
// venn
{const c=venn.getContext("2d");c.fillStyle="#ff5a5a";c.fillRect(10,10,380,270);c.lineWidth=5;c.strokeStyle="#000";c.strokeRect(10,10,380,270);
 const A=[155,145],B=[245,145],R=95;c.save();c.beginPath();c.arc(...A,R,0,7);c.clip();c.beginPath();c.arc(...B,R,0,7);c.fillStyle="#fff";c.fill();c.restore();
 for(const p of [A,B]){c.beginPath();c.arc(...p,R,0,7);c.stroke();}
 c.fillStyle="#000";c.font="bold 13px sans-serif";c.textAlign="center";
 c.fillText("raw only",95,140);c.fillText(String(D.rawT-D.both),95,160);c.fillText("raw ∧ rewired",200,140);c.fillText(String(D.both),200,160);
 c.fillText("rewired",305,130);c.fillText("only",305,146);c.fillText(String(69-D.both),305,160);c.fillText("NAND = "+(D.total-D.both)+" of "+D.total,200,265);}
// mix128
const mix=(m,p1,p2)=>{const h=m/128*360,l=p2?0.62:0.48,s=0.55,k=n=>(n+h/30)%12,a=s*Math.min(l,1-l),f=n=>l-a*Math.max(-1,Math.min(k(n)-3,9-k(n),1));
 const w=0.45+0.25*p1;return [0,8,4].map((n,i)=>Math.round(C.base[i]*(1-w)+f(n)*255*w));};
const rgb=a=>"rgb("+a.join(",")+")";
// disk
{const c=disk.getContext("2d"),cx=200,cy=215,R=190;c.strokeStyle="#4b5563";c.lineWidth=1;
 for(const r of [0.45,0.75,1]){c.beginPath();c.arc(cx,cy,R*r,Math.PI,0);c.stroke();}
 for(let i=0;i<=16;i++){const t=Math.PI*i/16;c.beginPath();c.moveTo(cx,cy);c.lineTo(cx+R*Math.cos(t),cy-R*Math.sin(t));c.stroke();}
 D.bytes.forEach((b,i)=>{const m=b&127,p1=b>>7,p2=[...m.toString(2)].filter(x=>x==="1").length&1,t=Math.PI*m/128,
  r=R*((p1?0.75:0.45)+(i%23)/23*0.22);c.fillStyle=rgb(mix(m,p1,p2));c.beginPath();c.arc(cx+r*Math.cos(t),cy-r*Math.sin(t),3.2,0,7);c.fill();});}
// byte map
{const c=map.getContext("2d"),s=15.5;for(let i=0;i<256;i++){const x=8+(i%16)*s*1.55,y=4+Math.floor(i/16)*s;
 if(i<D.bytes.length){const b=D.bytes[i],m=b&127,p1=b>>7,p2=[...m.toString(2)].filter(x=>x==="1").length&1;c.fillStyle=rgb(mix(m,p1,p2));}else{c.fillStyle="#2a3140";}
 c.fillRect(x,y,s*1.55-2,s-2);}}
// formats
{const c=fmt.getContext("2d"),cols=Object.entries(D.fmt),W=1290/3,cell=3,per=96;c.font="13px monospace";
 cols.forEach(([k,v],j)=>{const x0=j*W+20;c.fillStyle=C.ink;c.fillText(k+"  "+v.bytes+" B",x0,16);
  const s=v.bits,uMask=new Set(v.uBytes);
  for(let i=0;i<s.length;i++){const x=x0+(i%per)*4,y=26+Math.floor(i/per)*3.3;c.fillStyle=uMask.has(i>>3)?"#9ca3af":s[i]==="1"?"#BEBBDE":"#141a3a";c.fillRect(x,y,cell,cell-1);}
  c.fillStyle=C.dim;c.fillText("F="+(v.F*100).toFixed(0)+"% T="+(v.T*100).toFixed(0)+"% U="+(v.U*100).toFixed(1)+"%",x0,290);});}
// checks
chk.innerHTML=D.checks.map(([n,o,note])=>'<tr><td class="'+(o?"ok":"no")+'">'+(o?"T":"F")+'</td><td>'+n+(note?' <span class="s">('+note+')</span>':"")+'</td></tr>').join("")
 +Object.entries(D.verifyMeasured).map(([k,v])=>'<tr><td class="s">U→</td><td>'+k+' = '+v+'</td></tr>').join("");
</script>`;
fs.writeFileSync(path.join(dir, "ctx.html"), html);
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1352, height: 1100 }, deviceScaleFactor: 2 });
  await p.setContent(html); await p.waitForTimeout(200);
  const el = await p.$(".wrap"); await el.screenshot({ path: path.join(dir, "ctx.png") });
  await b.close(); console.log("wrote ctx.html, ctx.png");
})();
