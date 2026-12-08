// Test terminów i komunikatów o przerwie (uruchamiany przed każdym wdrożeniem w deploy.yml).
// Sprawdza każdy dzień od 1 listopada do 31 stycznia dla każdego rodzaju produktu, z ustawieniami z src/data/config.js.
// Po buildzie (node tools/test-terminy.mjs prod) sprawdza też zbudowany HTML.
import { BREAK, XMAS } from '../src/data/config.js';
import { termin, wPrzerwie, dodajRobocze, dzis } from '../src/scripts/terminy.js';
import fs from 'node:fs';
import { execFileSync } from 'node:child_process';
import { DNI } from '../src/scripts/terminy.js';
const bad = []; const err = (m) => bad.push(m);
const y = +BREAK.from.slice(0, 4), start = new Date(Date.UTC(y, 10, 1)), stop = new Date(Date.UTC(y + 1, 0, 31));
if (!(BREAK.show <= BREAK.from && BREAK.from <= BREAK.to)) err(`BREAK: zła kolejność dat ${JSON.stringify(BREAK)}`);
const resumeIso = dodajRobocze(BREAK.to, 1, BREAK);
const resumeTxt = new Date(resumeIso + 'T12:00:00Z').toLocaleDateString('pl-PL', { day: 'numeric', month: 'long', timeZone: 'UTC' });
if (BREAK.resume !== resumeTxt) err(`BREAK.resume = „${BREAK.resume}”, a pierwszy dzień pracy po przerwie to ${resumeTxt}`);
if (!(XMAS.pers <= XMAS.to)) err(`XMAS.pers (${XMAS.pers}) musi być najpóźniej XMAS.to`);
if (XMAS.to >= BREAK.from) err(`XMAS.to (${XMAS.to}) musi być przed przerwą (${BREAK.from})`);
for (let d = new Date(start); d <= stop; d.setUTCDate(d.getUTCDate() + 1)) {
  const t = d.toISOString().slice(0, 10);
  for (const k of ['ready', 'files', 'gift', 'video']) { // video – montaż filmu, usługa elektroniczna (bez wysyłki)
    const r = termin(k, t, BREAK, XMAS), tag = `${t} ${k}:`;
    for (const x of [r.od, r.do, r.podglad].filter(Boolean)) {
      if (wPrzerwie(x, BREAK)) err(`${tag} data ${x} wypada w przerwie`);
      if (x <= t) err(`${tag} data ${x} nie jest po dniu zamówienia`);
      const w = new Date(x + 'T12:00:00Z').getUTCDay(); if (!w || w === 6) err(`${tag} data ${x} to weekend`);
    }
    if (r.od > r.do) err(`${tag} odwrócony zakres ${r.od}–${r.do}`);
    // zakres przechodzący przez przerwę musi mieć wyjaśnienie
    if (r.od < BREAK.from && r.do > BREAK.to && !r.przerwa) err(`${tag} zakres przez przerwę bez wyjaśnienia`);
    if (r.przerwa && !/przerwę/.test(r.html)) err(`${tag} brak tekstu o przerwie`);
    if (!r.przerwa && /przerw/.test(r.html)) err(`${tag} tekst o przerwie bez powodu`);
    // usługa elektroniczna: żadnej wysyłki, tylko link do pobrania, bez obietnic świątecznych
    if (k === 'video') {
      if (/wysył|paczkom|kurier/i.test(r.html)) err(`${tag} tekst o wysyłce przy usłudze elektronicznej: ${r.html}`);
      if (!/link do pobrania/.test(r.html)) err(`${tag} brak „link do pobrania”`);
      if (/zamówień złożonych do|przed świętami/.test(r.html)) err(`${tag} świąteczny termin wysyłki przy usłudze elektronicznej`);
      if (/NaN|undefined|Invalid/.test(r.html)) err(`${tag} błędny tekst: ${r.html}`);
      continue;
    }
    // personalizowane do XMAS.pers – wysyłka przed przerwą
    if (k !== 'ready' && t <= XMAS.pers && r.do >= BREAK.from) err(`${tag} zamówienie do ${XMAS.pers}, a wysyłka ${r.do} po początku przerwy`);
    if (/zamówień złożonych do/.test(r.html) !== (k !== 'ready' && t <= XMAS.pers && r.do < BREAK.from && dodajRobocze(t, 12, BREAK) >= BREAK.from && r.do !== dodajRobocze(t, k === 'files' ? 7 : 12, BREAK))) err(`${tag} zły dopisek o terminie do ${XMAS.pers}`);
    // „wyślemy przed świętami” tylko dla gotowych prezentów do XMAS.to
    if (/przed świętami/.test(r.html) !== (k === 'ready' && t <= XMAS.to)) err(`${tag} zły komunikat „przed świętami”`);
    if (/przed świętami/.test(r.html) && r.do >= BREAK.from) err(`${tag} obiecuje święta, a wysyłka ${r.do} po początku przerwy`);
    if (/NaN|undefined|Invalid/.test(r.html)) err(`${tag} błędny tekst: ${r.html}`);
  }
  // komunikat w kasie „zaczniemy realizować od …” tylko w czasie przerwy
  if (wPrzerwie(t, BREAK) !== (t >= BREAK.from && t <= BREAK.to)) err(`${t}: komunikat w kasie w złym dniu`);
}
// mail z potwierdzeniem (serwer PHP, api/terminy.php) musi podać ten sam termin co karta produktu
{
  const cases = [];
  for (let d = new Date(start); d <= stop; d.setUTCDate(d.getUTCDate() + 1)) for (const k of Object.keys(DNI)) cases.push([k, d.toISOString().slice(0, 10)]);
  let srv = null;
  try { srv = JSON.parse(execFileSync('php', [new URL('test-terminy.php', import.meta.url).pathname], { input: JSON.stringify({ T: { break: BREAK, xmas: XMAS, dni: DNI }, cases }) }).toString()); }
  catch (e) { err('nie udało się uruchomić PHP (tools/test-terminy.php): ' + e.message.split('\n')[0]); }
  if (srv) cases.forEach(([k, t], i) => {
    const r = termin(k, t, BREAK, XMAS), s = srv[i], karta = r.html.replace(/<span.*$/, '').replace(/<[^>]+>/g, '');
    if (s.od !== r.od || s.do !== r.do || (s.podglad ?? null) !== (r.podglad ?? null)) err(`${t} ${k}: mail ${s.od}–${s.do} (podgląd ${s.podglad}), karta ${r.od}–${r.do} (podgląd ${r.podglad})`);
    else if (!karta.includes(s.tekst)) err(`${t} ${k}: tekst w mailu „${s.tekst}” nie zgadza się z kartą „${karta}”`);
  });
}
// czas polski, nie UTC: 8.12 00:30 w Polsce = 7.12 23:30 UTC
if (dzis(new Date('2026-12-07T23:30:00Z')) !== '2026-12-08') err('dzis() nie liczy czasu polskiego');
// zbudowana strona
const dir = process.argv[2];
if (dir) {
  const pages = fs.readdirSync(dir).filter((f) => f.endsWith('.html'));
  let checked = 0;
  for (const f of pages) {
    const h = fs.readFileSync(`${dir}/${f}`, 'utf8');
    const co = h.match(/<div id="coBrk"[^>]*>/);
    if (co) { checked++; if (!/class="[^"]*\bhidden\b/.test(co[0])) err(`${f}: komunikat o przerwie w kasie widoczny domyślnie`); }
    const b = h.match(/<div id="brk"[^>]*>/); if (b && !/\shidden[\s>]/.test(b[0])) err(`${f}: pasek przerwy widoczny domyślnie`);
    // usługa elektroniczna (montaż filmu): bez wysyłki na karcie i w danych strukturalnych
    if (/data-kind="video"/.test(h)) { const m = h.match(/<span id="eta"[^]*?<\/span><\/span>/); if (m && /Paczkomat|kurier|wysył/i.test(m[0].replace(/<[^>]+>/g, ''))) err(`${f}: wysyłka przy usłudze elektronicznej`); if (/shippingDetails/.test(h)) err(`${f}: shippingDetails przy usłudze elektronicznej`); if (/Dostawa i płatność/.test(h)) err(`${f}: sekcja „Dostawa i płatność” przy usłudze elektronicznej`); }
    const e = h.match(/<span id="eta"[^>]*>/); if (e && !/data-bfrom="\d{4}-\d\d-\d\d"[^>]*data-bto="\d{4}-\d\d-\d\d"/.test(e[0])) err(`${f}: termin bez dat przerwy`);
  }
  if (!checked) err('w zbudowanej stronie nie ma kasy (coBrk)');
  // szablon maila z potwierdzeniem: termin tylko z serwera ({{shipWhen}}), bez sztywnego „5–10 dni roboczych” jako terminu wysyłki
  const mp = `${dir}/api/emails/potwierdzenie.html`;
  if (!fs.existsSync(mp)) err('brak szablonu maila api/emails/potwierdzenie.html');
  else { const m = fs.readFileSync(mp, 'utf8'); if ((m.match(/\{\{shipWhen\}\}/g) || []).length < 3) err('mail z potwierdzeniem: brak {{shipWhen}} w blokach PRS/FIL/GEN'); if (!/<!--DIG-->[\s\S]*\{\{shipWhen\}\}[\s\S]*nic nie wysyłamy[\s\S]*<!--\/DIG-->/.test(m)) err('mail z potwierdzeniem: brak bloku DIG (montaż filmu – link, bez wysyłki)'); if (/\{\{lead\}\}|Realizacja zwykle|zwykle w \d/.test(m)) err('mail z potwierdzeniem: sztywny termin zamiast {{shipWhen}}'); }
  const wh = fs.readFileSync(new URL('../api/webhook.php', import.meta.url), 'utf8');
  if (!/'show_dig' => \$allDig/.test(wh) || !/'show_gen' => [^,]*!\$allDig/.test(wh)) err('api/webhook.php: zamówienie z samym montażem filmu musi dostać blok DIG zamiast wysyłki');
  if (!/'shipWhen' => \$tz\['tekst'\]/.test(wh)) err('api/webhook.php nie podaje shipWhen z t_zamowienie()');
  // montaż filmu w katalogu serwera = usługa cyfrowa (t_kind → video, kasa: plik do pobrania)
  const cat = JSON.parse(fs.readFileSync(`${dir}/api/catalog.json`, 'utf8'));
  const digi = Object.entries(cat.products).filter(([, p]) => p.dig).map(([s]) => s);
  if (cat.products['montaz-filmu'] && !cat.products['montaz-filmu'].dig) err('api/catalog.json: montaz-filmu bez dig – mail i kasa potraktują go jak paczkę');
  if (!cat.terminy?.dni?.video) err('api/catalog.json: brak terminy.dni.video');
  console.log(`HTML: ${pages.length} stron, kasa na ${checked}, usługi cyfrowe: ${digi.join(', ') || 'brak'}`);
}
if (bad.length) { console.error(`BŁĘDY TERMINÓW (${bad.length}):\n` + bad.slice(0, 40).join('\n')); process.exit(1); }
console.log('Terminy OK');
