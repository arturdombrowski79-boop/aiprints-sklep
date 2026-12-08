// Lista wariantów bez własnego zdjęcia (do dorobienia na koparce, potem ręczny przegląd).
// node tools/warianty-braki.mjs [--md plik.md] [--json plik.json]
// Pomija warianty różniące się tylko rozmiarem/nakładem (A4/A3, 30×40, 25 szt.) i produkty z podglądem na żywo.
import fs from 'node:fs';
import cat from '../src/data/catalog.json' with { type: 'json' };
import { optionsOf } from '../src/data/copy.js';
import { PREVIEW } from '../src/data/preview.js';
import { variantImgs, vfile, MAP } from '../src/data/warianty.js';

const SIZE = /^(A\d|B\d|SRA3|\d+([,.]\d+)?\s*(×|x|cm|mm|szt|el\b|\s*\(|$)|\d+–\d+\s*szt|arkusz|Ø|popularne|(czarno-biały|kolor) (A|SRA)|.*\d+\s*×\s*\d+.*– PCV)/i;
const SKIP = new Set(['druk-cyfrowy-arkusz', 'druk-uv-na-plycie', 'pieczatki-firmowe', 'oznakowanie-gabinetu', 'oznakowanie-higieniczne-gabinetu', 'logo-gotowe', 'otwieracz-karta', 'smok-flexi', 'szyld-okragly-logo', 'topper-bok-tortu', 'litery-z-folii', 'etui-telefon-uv', 'tablica-wejscie-zarzadca', 'znaki-zakazu', 'tablica-ogloszen', 'bombka-akryl-zloty', 'tablica-komunia', 'mechanizm-cichy', 'ulotki-salon', 'terminarzyki-wizyt', 'folia-samoprzylepna-druk', 'folia-mrozona-nadruk', 'godziny-otwarcia']);
const err = [];
for (const [s, m] of Object.entries(MAP)) {
  if (s.startsWith('_')) continue;
  const p = cat.products.find((x) => x.slug === s), o = p && optionsOf(p);
  if (!o) { err.push(`${s}: brak produktu z wariantami`); continue; }
  for (const k of Object.keys(m)) { const kk = k === '_on' ? m[k] : k; if (!o.opts.some((x) => x.k === kk)) err.push(`${s}: nie ma wariantu „${kk}”`); }
  for (const [k, f] of Object.entries(m)) if (k !== '_on' && !fs.existsSync('public/' + f)) err.push(`${s}: brak pliku ${f}`);
}
const rows = [];
for (const p of cat.products) {
  if (p.hidden || p.calc || p.mont || SKIP.has(p.slug) || PREVIEW[p.slug]?.vars || PREVIEW[p.slug]?.th) continue;
  const o = optionsOf(p); if (!o || o.opts.length < 2) continue;
  const vis = o.opts.filter((x) => !SIZE.test(x.k));
  if (vis.length < 2) continue;
  const { imgs, on } = variantImgs(p.slug, o.opts.map((x) => x.k));
  const miss = vis.filter((x) => !imgs[x.k] && x.k !== on);
  if (miss.length) rows.push({ slug: p.slug, name: p.name, on, ref: p.gallery?.[0] || p.img, miss: miss.map((x) => ({ k: x.k, file: vfile(p.slug, x.k) })) });
}
if (err.length) { console.error('BŁĘDY w src/data/warianty-zdjecia.json:\n' + err.join('\n')); process.exitCode = 1; }
const n = rows.reduce((a, r) => a + r.miss.length, 0);
console.log(`${rows.length} produktów, ${n} wariantów bez zdjęcia`);
for (const r of rows) console.log(`${r.slug}${r.on ? ` (na zdjęciach: ${r.on})` : ''}: ${r.miss.map((m) => m.k).join(' | ')}`);
const a = process.argv;
if (a.includes('--json')) fs.writeFileSync(a[a.indexOf('--json') + 1], JSON.stringify(rows, null, 1));
if (a.includes('--md')) fs.writeFileSync(a[a.indexOf('--md') + 1], `# Warianty bez własnego zdjęcia (${new Date().toISOString().slice(0, 10)})\n\n${rows.length} produktów, ${n} wariantów. Nowe zdjęcie zapisać jako \`public/<plik>\` (1200×900), potem \`python3 tools/webp.py\` – sklep podpina je sam.\n\n| Produkt | Na zdjęciach teraz | Brakuje zdjęcia wariantu | Plik |\n|---|---|---|---|\n` + rows.flatMap((r) => r.miss.map((m, i) => `| ${i ? '' : `${r.name} (\`${r.slug}\`)`} | ${i ? '' : r.on || '?'} | ${m.k} | \`${m.file}\` |`)).join('\n') + '\n');
