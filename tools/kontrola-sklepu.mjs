// Cotygodniowa kontrola sklepu NA ŻYWO (workflow .github/workflows/kontrola-sklepu.yml, też ręcznie):
//   node tools/kontrola-sklepu.mjs [https://aiprints.pl]
// Sprawdza: wszystkie adresy z sitemap (kod 200), każdą kartę produktu na telefonie (błędy JS, przewijanie w bok,
// cena, termin realizacji spójny z config.js), dodanie do koszyka gotowych prezentów, kasę (komunikat o przerwie
// tylko w przerwie, suma), API: ping płatności, paczkomaty. Statystyki sklepu NIE są zaśmiecane (ev.php i analityka blokowane).
import { createRequire } from 'node:module';
const { chromium } = createRequire(import.meta.url)('playwright');
import fs from 'node:fs';
import { BREAK, XMAS } from '../src/data/config.js';
import { termin, dzis, wPrzerwie } from '../src/scripts/terminy.js';
const BASE = (process.argv[2] || 'https://aiprints.pl').replace(/\/$/, '');
const cat = JSON.parse(fs.readFileSync(new URL('../src/data/catalog.json', import.meta.url)));
const bad = [], warn = [], info = [];
const UA = 'AiPrints-kontrola/1.0 (+https://aiprints.pl)';
const today = dzis();

// 1) sitemap → kody odpowiedzi
const sm = await (await fetch(BASE + '/sitemap.xml', { headers: { 'user-agent': UA } })).text();
const urls = [...sm.matchAll(/<loc>([^<]+)<\/loc>/g)].map((m) => m[1].replace('https://aiprints.pl', BASE));
// serwer LH.pl ogranicza liczbę zapytań (429) – idziemy po kolei, z przerwą i ponowieniem
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
async function get(u, opt = {}) { for (let t = 0; t < 5; t++) { const r = await fetch(u, { headers: { 'user-agent': UA }, ...opt }); if (r.status !== 429 && r.status !== 503) return r; await sleep((+r.headers.get('retry-after') || 5 * (t + 1)) * 1000); } return fetch(u, { headers: { 'user-agent': UA }, ...opt }); }
const codes = {};
for (const u of urls) { try { const r = await get(u, { redirect: 'manual' }); codes[u] = r.status; if (r.status !== 200) bad.push(`Strona ${u} → kod ${r.status}`); } catch (e) { bad.push(`Strona ${u} → błąd ${e.message}`); } await sleep(350); }
info.push(`Sitemap: ${urls.length} adresów sprawdzonych`);

// 2) API
const j = async (p) => { const r = await get(BASE + p); return [r.status, await r.json().catch(() => null)]; };
{ const [s, d] = await j('/api/ping.php'); if (s !== 200 || !d?.ok) bad.push(`/api/ping.php: ${s} ${JSON.stringify(d)}`); else if (!d.stripe) bad.push('Płatności Stripe wyłączone (ping: stripe=false)'); else if (d.test) bad.push('Stripe w trybie TESTOWYM na żywej stronie'); else info.push('Płatności Stripe: włączone (tryb live)'); }
{ const [s, d] = await j('/api/paczkomaty.php?q=41-500'); if (s !== 200 || !d?.items?.length) warn.push(`Wyszukiwarka paczkomatów nie zwraca wyników (${s}) – klienci muszą wpisywać kod ręcznie`); else info.push(`Paczkomaty: ${d.items.length} wyników dla 41-500`); }

// 3) karty produktów na telefonie
const b = await chromium.launch();
const ctx = await b.newContext({ viewport: { width: 390, height: 844 }, deviceScaleFactor: 1, userAgent: UA + ' Mobile', locale: 'pl-PL', timezoneId: 'Europe/Warsaw' });
await ctx.route(/api\/ev\.php|googletagmanager|google-analytics|googleadservices|doubleclick|facebook|fbevents|tiktok|clarity/, (r) => r.abort());
await ctx.addInitScript(() => { try { localStorage.setItem('cookies', JSON.stringify({ a: false, m: false })); } catch (e) { } });
const prods = cat.products.filter((p) => codes[`${BASE}/${p.slug}`] === 200 || codes[`${BASE}/${p.slug}.html`] === 200);
info.push(`Karty produktów w sitemap: ${prods.length} z ${cat.products.length} w katalogu`);
let ok = 0, addOk = 0, addTry = 0;
const pg = await ctx.newPage(); let errs = [];
pg.on('pageerror', (e) => errs.push(e.message));
for (const p of prods) {
  errs = [];
  try {
    let r; for (let t = 0; t < 4; t++) { r = await pg.goto(`${BASE}/${p.slug}`, { waitUntil: 'domcontentloaded', timeout: 30000 }); if (r && r.status() !== 429) break; await sleep(8000 * (t + 1)); errs = []; }
    await pg.waitForTimeout(1200);
    if (!r || r.status() !== 200) { bad.push(`${p.slug}: kod ${r && r.status()}`); continue; }
    const d = await pg.evaluate(() => ({ sw: document.documentElement.scrollWidth, w: innerWidth, eta: document.getElementById('eta')?.textContent.trim() || null, price: document.getElementById('price')?.textContent.trim() || null, add: !!document.getElementById('add') }));
    if (d.sw > d.w + 2) bad.push(`${p.slug}: strona szersza niż ekran telefonu (${d.sw} > ${d.w} px)`);
    if (errs.length) bad.push(`${p.slug}: błąd JS – ${errs[0].slice(0, 120)}`);
    if (p.price && d.add && !d.price) warn.push(`${p.slug}: brak ceny na karcie`);
    if (d.eta) {
      const exp = termin(p.digital ? 'video' : p.kind, today, BREAK, XMAS).html.replace(/<[^>]+>/g, '').replace(/\s+/g, ' ').trim();
      if (d.eta.replace(/\s+/g, ' ') !== exp) bad.push(`${p.slug}: termin na stronie „${d.eta}” ≠ oczekiwany „${exp}” (stara wersja strony?)`);
      if (/NaN|undefined|Invalid/.test(d.eta)) bad.push(`${p.slug}: zepsuty termin „${d.eta}”`);
    }
    if (p.kind === 'ready' && d.add && addTry < 60) {
      addTry++;
      const before = await pg.evaluate(() => JSON.parse(localStorage.getItem('aiprints-cart-v1') || '{"items":[]}').items?.length || 0);
      // klik i czekanie do 4 s na zmianę koszyka; drugi klik, gdy strona była jeszcze wolna (LH.pl pod obciążeniem)
      const n = () => pg.evaluate(() => JSON.parse(localStorage.getItem('aiprints-cart-v1') || '{"items":[]}').items?.length || 0);
      let after = before;
      for (let t = 0; t < 2 && after <= before; t++) {
        await pg.click('#add', { timeout: 8000 }).catch(() => {});
        for (let w = 0; w < 8 && after <= before; w++) { await pg.waitForTimeout(500); after = await n(); }
      }
      if (after > before) addOk++; else bad.push(`${p.slug}: gotowy prezent nie dodaje się do koszyka`);
    }
    ok++;
  } catch (e) { bad.push(`${p.slug}: ${e.message.split('\n')[0]}`); }
}
info.push(`Karty sprawdzone: ${ok}; gotowe prezenty dodane do koszyka: ${addOk}/${addTry}`);

// 4) kasa (koszyk z poprzedniego kroku)
try {
  await pg.goto(`${BASE}/kalendarz-adwentowy-mikolaj`); await pg.waitForTimeout(800); await pg.click('#add');
  await pg.waitForTimeout(1200); await pg.click('#toCo', { timeout: 8000 }); await pg.waitForTimeout(1500);
  const k = await pg.evaluate(() => ({ on: document.getElementById('co').classList.contains('on'), brk: !document.getElementById('coBrk').classList.contains('hidden'), txt: document.getElementById('co').innerText }));
  if (!k.on) bad.push('Kasa się nie otwiera po „Przejdź do kasy”');
  if (k.brk !== wPrzerwie(today, BREAK)) bad.push(`Kasa: komunikat o przerwie ${k.brk ? 'widoczny poza przerwą' : 'niewidoczny w czasie przerwy'}`);
  if (/NaN|undefined/.test(k.txt)) bad.push('Kasa: w treści jest NaN/undefined');
  info.push(`Kasa: otwiera się ${k.on ? 'tak' : 'NIE'}, komunikat o przerwie ${k.brk ? 'widoczny' : 'ukryty'} (dziś ${today})`);
} catch (e) { bad.push('Kasa: ' + e.message.split('\n')[0]); }
await b.close();

// 5) ustawienia dat (to samo co test przed wdrożeniem)
if (today > BREAK.to) warn.push(`Przerwa ${BREAK.from}–${BREAK.to} minęła – ustaw następną w BREAK (config.js) albo zostaw`);
if (today > XMAS.to && today < BREAK.from) info.push('Obietnica „przed świętami” już nieaktywna (po XMAS.to)');

const md = `# Kontrola sklepu ${today}\n\n${bad.length ? `## ❌ Błędy (${bad.length})\n${bad.map((x) => '- ' + x).join('\n')}\n\n` : '## ✅ Bez błędów\n\n'}${warn.length ? `## ⚠️ Uwagi\n${warn.map((x) => '- ' + x).join('\n')}\n\n` : ''}## Sprawdzono\n${info.map((x) => '- ' + x).join('\n')}\n`;
console.log(md);
if (process.env.GITHUB_STEP_SUMMARY) fs.appendFileSync(process.env.GITHUB_STEP_SUMMARY, md);
fs.writeFileSync('kontrola-sklepu.md', md);
process.exit(bad.length ? 1 : 0);
