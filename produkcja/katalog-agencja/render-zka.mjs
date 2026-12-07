// node render-zka.mjs /abs/zka-<branza>.html → .pdf (A4 poziomo ×2, bez spadu) + -strona-N.png
import { createRequire } from 'module';
const { chromium } = createRequire(import.meta.url)('playwright');
const src = process.argv[2], base = src.replace(/\.html$/, '');
const b = await chromium.launch(); const p = await b.newPage({ deviceScaleFactor: 2 });
await p.goto('file://' + src); await p.evaluate(() => document.fonts.ready);
await p.pdf({ path: base + '.pdf', width: '297mm', height: '210mm', printBackground: true, preferCSSPageSize: true });
await p.setViewportSize({ width: 1200, height: 900 });
const pgs = await p.$$('.pg'); for (let i = 0; i < pgs.length; i++) await pgs[i].screenshot({ path: `${base}-strona-${i + 1}.png` });
await b.close();
