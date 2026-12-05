// node render.mjs /abs/plik.html → plik.pdf (A5 + spad 3 mm), plik-A4-dupleks.pdf ([4|1], [2|3]; obrót po krótkiej krawędzi), plik-strona-N.png
import { createRequire } from 'module';
const { chromium } = createRequire(import.meta.url)('playwright');
const src = process.argv[2]; const base = src.replace(/\.html$/, '');
const b = await chromium.launch();
const p = await b.newPage({ deviceScaleFactor: 2 });
await p.goto('file://' + src); await p.evaluate(() => document.fonts.ready);
await p.pdf({ path: base + '.pdf', width: '154mm', height: '216mm', printBackground: true, preferCSSPageSize: true });
await p.setViewportSize({ width: 1200, height: 900 });
const pgs = await p.$$('.pg');
for (let i = 0; i < pgs.length; i++) await pgs[i].screenshot({ path: `${base}-strona-${i + 1}.png` });
await p.evaluate(() => {
  const s = [...document.querySelectorAll('.pg')];
  const st = document.createElement('style');
  st.textContent = '@page{size:297mm 210mm;margin:0}.sheet{width:297mm;height:210mm;display:flex;page-break-after:always;overflow:hidden}.trim{width:148.5mm;height:210mm;overflow:hidden;position:relative}.trim .pg{position:absolute;left:-3mm;top:-3mm;page-break-after:auto}';
  document.head.appendChild(st);
  const mk = (a, c) => { const sh = document.createElement('div'); sh.className = 'sheet';
    for (const x of [a, c]) { const t = document.createElement('div'); t.className = 'trim'; t.appendChild(x); sh.appendChild(t); }
    document.body.appendChild(sh); };
  mk(s[3], s[0]); mk(s[1], s[2]);
});
await p.pdf({ path: base + '-A4-dupleks.pdf', width: '297mm', height: '210mm', printBackground: true, preferCSSPageSize: true });
await b.close();
