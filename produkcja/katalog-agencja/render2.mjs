// node render2.mjs /abs/plik.html W H  → plik.pdf (ze spadem 3 mm), plik-strona-N.png, plik-A4.pdf (kopie obok siebie na A4 poziomo, bez spadu, dupleks po krótkiej krawędzi)
import { createRequire } from 'module';
const { chromium } = createRequire(import.meta.url)('playwright');
const [src, W, H] = [process.argv[2], +process.argv[3], +process.argv[4]]; const base = src.replace(/\.html$/, '');
const B = 3, PW = W + 2 * B, PH = H + 2 * B, n = Math.floor(297 / W);
const b = await chromium.launch(); const p = await b.newPage({ deviceScaleFactor: 2 });
await p.goto('file://' + src); await p.evaluate(() => document.fonts.ready);
await p.pdf({ path: base + '.pdf', width: PW + 'mm', height: PH + 'mm', printBackground: true, preferCSSPageSize: true });
await p.setViewportSize({ width: 1400, height: 1000 });
const pgs = await p.$$('.pg'); for (let i = 0; i < pgs.length; i++) await pgs[i].screenshot({ path: `${base}-strona-${i + 1}.png` });
await p.evaluate(({ W, H, n, B }) => {
  const s = [...document.querySelectorAll('.pg')]; const st = document.createElement('style');
  st.textContent = `@page{size:297mm 210mm;margin:0}.sheet{width:297mm;height:210mm;display:flex;justify-content:center;page-break-after:always;overflow:hidden}.trim{width:${W}mm;height:${H}mm;overflow:hidden;position:relative;outline:.1mm solid #ddd}.trim .pg{position:absolute;left:-${B}mm;top:-${B}mm}`;
  document.head.appendChild(st);
  for (const pg of s) { const sh = document.createElement('div'); sh.className = 'sheet';
    for (let i = 0; i < n; i++) { const t = document.createElement('div'); t.className = 'trim'; t.appendChild(i ? pg.cloneNode(true) : pg); sh.appendChild(t); }
    document.body.appendChild(sh); }
}, { W, H, n, B });
await p.pdf({ path: base + '-A4.pdf', width: '297mm', height: '210mm', printBackground: true, preferCSSPageSize: true });
await b.close();
