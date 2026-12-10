import gsap from 'gsap';
import { tooBig, DIGITAL, NOBOX } from '../data/ship.js';
import { dzis, wPrzerwie } from './terminy.js';
const FREE_FROM = 149; // darmowa dostawa od (zł) – musi się zgadzać z free w tools/api_catalog.mjs
const $ = (id) => document.getElementById(id);
const $$ = (s) => [...document.querySelectorAll(s)];
export const zl = (v) => (Math.round(v * 100) / 100).toFixed(2).replace('.', ',').replace(',00', '') + ' zł';

const KEY = 'aiprints-cart-v1';
const load = () => { try { return JSON.parse(localStorage.getItem(KEY)) || null; } catch (e) { return null; } };
const S = load() || { items: [], add: { box: false, card: false, exp: false }, disc: false };
if (S.disc && typeof S.disc !== 'object') S.disc = false; // stary zapis (zawsze WITAMY10)
const save = () => { try { localStorage.setItem(KEY, JSON.stringify(S)); } catch (e) { } };
const ADD = { box: 19, card: 9, exp: 0 };
const count = () => S.items.reduce((s, i) => s + i.qty, 0);
const boxable = () => S.items.reduce((s, i) => s + (i.boxable !== false ? i.qty : 0), 0); // pudełko/kartka tylko do prezentów (nie do towarów na m², banerów itp.)
const boxN = () => S.items.reduce((s, i) => s + (i.boxable !== false && !NOBOX.includes(i.slug) ? i.qty : 0), 0); // pudełko premium – bez desek (za duże)
function totals() {
  const sub = S.items.reduce((s, i) => s + i.price * i.qty, 0) + (S.items.length ? (S.add.box ? ADD.box * boxN() : 0) + (S.add.card && boxable() ? ADD.card : 0) + (S.add.exp ? ADD.exp : 0) : 0);
  const d = S.disc ? Math.round(sub * S.disc.p) / 100 : 0; return { sub, d, after: sub - d };
}
let lenis = null, toastFn = () => { };
export function thumb(dataUrl) {
  return new Promise((res) => { const im = new Image(); im.onload = () => { const c = document.createElement('canvas'); c.width = c.height = 180; const g = c.getContext('2d'); g.fillStyle = '#ebe6de'; g.fillRect(0, 0, 180, 180); const s = Math.max(180 / im.width, 180 / im.height); g.drawImage(im, (180 - im.width * s) / 2, (180 - im.height * s) / 2, im.width * s, im.height * s); res(c.toDataURL('image/jpeg', .8)); }; im.src = dataUrl; });
}

function lastOrder() { const el = $('lastOrd'); if (!el) return; let O = []; try { O = JSON.parse(localStorage.getItem('aiprints-orders') || '[]').filter((x) => !x.pending); } catch (e) { } const o = O[0]; if (!o) return; const st = ['Czeka na akceptację projektu', 'Projekt zaakceptowany', 'W produkcji', 'Wysłane', 'Doręczone'][o.status]; el.href = 'konto.html#zamowienie/' + o.no; el.innerHTML = `<i class="w-2 h-2 rounded-full ${o.status === 0 ? 'bg-acc animate-pulse' : 'bg-emerald-400'}"></i><span class="flex-1">Zamówienie #${o.no}: <b>${st}</b></span><span>→</span>`; el.classList.remove('hidden'); el.classList.add('flex'); }
export function renderCart() {
  lastOrder();
  const n = count(); $('cnt').textContent = n; $('cnt').style.transform = n ? 'scale(1)' : 'scale(0)';
  const box = $('items');
  if (!S.items.length) box.innerHTML = `<div class="text-center text-mute py-16"><div class="font-display text-[34px] text-ink">Pusto tutaj</div><p class="mt-2">Zaprojektuj swój prezent ✨</p></div>`;
  else box.innerHTML = S.items.map((i, ix) => `<div class="flex gap-4 py-4 border-b border-line"><img src="${i.img}" class="w-20 h-20 rounded-2xl object-cover bg-paper2"><div class="flex-1 text-[14px]"><b class="font-semibold">${i.title}</b>${i.pers === false ? '<div class="text-[12px] text-emerald-700">Bez personalizacji · 14 dni na zwrot</div>' : ''}${i.lines.map((l) => `<div class="text-[12.5px] text-mute">${l}</div>`).join('')}<button data-rm="${ix}" class="text-[12px] underline text-mute mt-1">Usuń</button></div><div class="text-right font-semibold text-[14px]">${zl(i.price * i.qty)}<div class="text-[12px] text-mute font-normal">${i.qty} × ${zl(i.price)}</div></div></div>`).join('') +
    (boxable() > 0 ? `<div class="text-[11.5px] tracking-[.16em] uppercase text-gold font-semibold mt-5 mb-2">Dodaj do prezentu</div>` : '') +
    [['box', 'Pudełko premium z wkładką', 'czarne, wkładka z pianki EVA', '+19 zł/szt.'], ['card', 'Kartka z Twoimi życzeniami', 'wydrukujemy i dołożymy', '+9 zł']].filter(([k]) => (k === 'box' ? boxN() : boxable()) > 0).map(([k, t, d, p]) =>
      `<label class="flex items-center gap-3 rounded-2xl border ${S.add[k] ? 'border-ink bg-white' : 'border-line bg-white/60'} px-4 py-3 mb-2 cursor-pointer text-[14px] transition"><input type="checkbox" data-ad="${k}" ${S.add[k] ? 'checked' : ''} class="w-[18px] h-[18px] accent-[#141210]"><span class="flex-1"><b class="font-medium">${t}</b><span class="block text-[12px] text-mute">${d}</span></span><b class="whitespace-nowrap">${p}</b></label>`).join('') +
    `<div class="flex gap-2 mt-3"><input id="code" placeholder="Kod rabatowy" value="${S.disc ? S.disc.c : ''}" class="flex-1 rounded-full border border-line bg-white px-4 py-2.5 text-[14px] outline-none focus:border-ink"><button id="codeB" class="rounded-full border border-ink px-4 text-[14px] font-medium">Użyj</button></div>`;
  const t = totals(); $('sSub').textContent = zl(t.sub); $('rDisc').classList.toggle('hidden', !S.disc); $('rDiscL').textContent = S.disc ? 'Rabat ' + S.disc.c : ''; $('sDisc').textContent = '−' + zl(t.d); $('sTot').textContent = zl(t.after);
  $('fs').classList.toggle('hidden', allDig()); if ($('toCoN')) $('toCoN').textContent = allDig() ? 'Płatność wybierzesz w następnym kroku' : 'Dostawę i płatność wybierzesz w następnym kroku'; // usługa cyfrowa – bez paska darmowej dostawy
  const left = Math.max(0, FREE_FROM - t.after), pct = Math.min(100, t.after / FREE_FROM * 100);
  $('fs').innerHTML = `${left > 0 ? `Brakuje <b>${zl(left)}</b> do darmowej dostawy` : '🎉 Masz <b>darmową dostawę</b>'}<div class="h-1.5 rounded-full bg-paper2 mt-2 overflow-hidden"><div id="fsBar" class="h-full rounded-full bg-gradient-to-r from-gold to-gold2 transition-all duration-700" style="width:0"></div></div>`;
  requestAnimationFrame(() => requestAnimationFrame(() => { const b = $('fsBar'); if (b) b.style.width = pct + '%'; }));
  $('toCo').disabled = !S.items.length; $('toCo').style.opacity = S.items.length ? 1 : .4;
  box.querySelectorAll('[data-rm]').forEach((b) => b.onclick = () => { S.items.splice(+b.dataset.rm, 1); save(); renderCart(); });
  box.querySelectorAll('[data-ad]').forEach((c) => c.onchange = () => { S.add[c.dataset.ad] = c.checked; save(); renderCart(); });
  const cb = $('codeB'); if (cb) cb.onclick = () => checkCode($('code').value);
}
// kod rabatowy sprawdza serwer (api/code.php, kody w api/config.php); bez serwera (podgląd) – kod demo WITAMY10
async function checkCode(v) {
  const c = String(v || '').trim().toUpperCase(); if (!c) { S.disc = false; save(); renderCart(); return; }
  let p = 0; await live();
  if (SERVER) { try { const r = await fetch('api/code.php?c=' + encodeURIComponent(c), { cache: 'no-store' }); const j = await r.json(); p = +j.pct || 0; } catch (e) { } }
  else p = c === 'WITAMY10' ? 10 : 0;
  S.disc = p ? { c, p } : false; save(); toastFn(p ? `Kod ${c}: −${p}% ✓` : 'Nieprawidłowy kod'); renderCart();
}
export function addRaw(items) { items.forEach((i) => S.items.push(i)); save(); renderCart(); openCart(); }
export function openCart() { window.ev && ev('cart'); renderCart(); $('drawer').classList.add('on'); $('scrim').classList.add('on'); if (innerWidth < 1024) lenis && lenis.stop(); }
export function closeCart() { $('drawer').classList.remove('on'); $('scrim').classList.remove('on'); lenis && lenis.start(); }

// pliki klienta (zdjęcie, logo) w pełnej rozdzielczości – w IndexedDB, w koszyku tylko identyfikator
const IDB = () => new Promise((ok, no) => { const r = indexedDB.open('aiprints', 1); r.onupgradeneeded = () => r.result.createObjectStore('designs', { keyPath: 'id' }); r.onsuccess = () => ok(r.result); r.onerror = () => no(r.error); });
const idbPut = async (o) => { try { const db = await IDB(); await new Promise((ok) => { const t = db.transaction('designs', 'readwrite'); t.objectStore('designs').put(o); t.oncomplete = ok; t.onerror = ok; }); } catch (e) { } };
const idbGet = async (id) => { try { const db = await IDB(); return await new Promise((ok) => { const r = db.transaction('designs').objectStore('designs').get(id); r.onsuccess = () => ok(r.result || null); r.onerror = () => ok(null); }); } catch (e) { return null; } };
export async function addItem(item, fromEl, then) {
  window.track && track('AddToCart', { value: (item.price || 0) * (item.qty || 1), ids: [item.slug], name: item.title, n: item.qty || 1 });
  const full = item.img; item.img = await thumb(full);
  if (item.photo || item.logo) { const id = 'F' + Date.now().toString(36) + Math.random().toString(36).slice(2, 6); await idbPut({ id, photo: item.photo, logo: item.logo }); item.files = id; }
  if (item.uplFiles) { const id = 'U' + Date.now().toString(36) + Math.random().toString(36).slice(2, 6); await idbPut({ id, files: item.uplFiles }); item.upl = id; item.uplN = item.uplFiles.length; }
  delete item.uplFiles; delete item.photo; delete item.logo; S.items.push(item); save();
  const r = fromEl.getBoundingClientRect(), c = $('cartBtn').getBoundingClientRect();
  const f = Object.assign(document.createElement('img'), { src: full }); f.className = 'fixed z-[95] rounded-3xl object-cover shadow-2xl pointer-events-none';
  Object.assign(f.style, { left: r.left + 'px', top: r.top + 'px', width: r.width + 'px', height: r.height + 'px' }); document.body.appendChild(f);
  gsap.to(f, { left: c.left + c.width / 2 - 12, top: c.top + c.height / 2 - 12, width: 24, height: 24, borderRadius: 12, opacity: .4, duration: .85, ease: 'power3.inOut', onComplete: () => { f.remove(); renderCart(); gsap.fromTo('#cartBtn', { scale: 1.12 }, { scale: 1, duration: .5, ease: 'elastic.out(1,.4)' }); then ? then() : openCart(); } });
}

// koszyk z samymi usługami cyfrowymi (montaż filmu) – bez wysyłki
const allDig = () => S.items.length > 0 && S.items.every((i) => DIGITAL.includes(i.slug));
const shipVal = () => { const v = +document.querySelector('[name=d]:checked').value; return totals().after >= FREE_FROM && v > 0 ? 0 : v; };
// dostawa: cena przy każdej metodzie (z darmową dostawą), paczkomat wyłączony dla dużych wydruków
function syncShip() {
  const free = totals().after >= FREE_FROM, big = S.items.some(tooBig);
  $$('[name=d]').forEach((r) => {
    const v = +r.value, lab = r.closest('label'), pr = lab.querySelector('[data-pr]'), isL = v > 0 && /Paczkomat/.test(lab.textContent);
    pr.innerHTML = v > 0 && free ? `<s class="font-normal text-[#8792a2] mr-1.5">${zl(v)}</s>0 zł` : (v ? zl(v) : '0 zł');
    r.disabled = isL && big; lab.classList.toggle('opacity-50', r.disabled); lab.classList.toggle('cursor-not-allowed', r.disabled);
    const ds = lab.querySelector('[data-ds]'); if (isL && ds) ds.textContent = big ? 'Niedostępny – duże wydruki nie zmieszczą się w paczkomacie' : 'Kod paczkomatu wpiszesz poniżej';
  });
  // usługi cyfrowe (montaż filmu): sam koszyk cyfrowy → „Plik do pobrania” zaznaczony; inaczej ta opcja ukryta
  const dig = allDig(), dl = document.querySelector('[data-dig]');
  document.querySelectorAll('#dl > label').forEach((l) => { if (!l.dataset.dig) l.classList.toggle('hidden', dig); });
  if ($('dlH')) $('dlH').textContent = dig ? 'Odbiór filmu' : 'Dostawa';
  if ($('cShipR')) $('cShipR').classList.toggle('hidden', dig);
  if (dl) { const r = dl.querySelector('input'); dl.classList.toggle('hidden', !dig); r.disabled = !dig; if (dig && !dl.dataset.auto) { r.checked = true; dl.dataset.auto = '1'; } if (!dig) { delete dl.dataset.auto; if (r.checked) document.querySelector('[name=d]').checked = true; } }
  const cur = document.querySelector('[name=d]:checked');
  if (cur.disabled) { const k = $$('[name=d]').find((r) => !r.disabled && /Kurier/.test(r.closest('label').textContent)); if (k) k.checked = true; }
  $('lkBox').classList.toggle('hidden', !/Paczkomat/.test(document.querySelector('[name=d]:checked').closest('label').textContent));
  $('bigNote').classList.toggle('hidden', !big);
}
function renderCo() {
  syncShip();
  const t = totals();
  $('coItems').innerHTML = S.items.map((i) => `<div class="flex gap-3 py-3 border-b border-[#eef1f4]"><img src="${i.img}" class="w-14 h-14 rounded-lg object-cover"><div class="flex-1 text-[13.5px]"><b class="font-semibold">${i.title}</b><div class="text-[12px] text-[#697386]">${i.lines[0] || ''} · ${i.qty} szt.</div></div><b class="text-[13.5px]">${zl(i.price * i.qty)}</b></div>`).join('') +
    (S.add.box && boxN() ? `<div class="flex justify-between text-[13px] text-[#697386] pt-2"><span>Pudełko premium</span><span>${zl(ADD.box * boxN())}</span></div>` : '') + (S.add.card && boxable() ? `<div class="flex justify-between text-[13px] text-[#697386]"><span>Kartka</span><span>9 zł</span></div>` : '') + (S.add.exp ? `<div class="flex justify-between text-[13px] text-[#697386]"><span>Ekspres</span><span>19 zł</span></div>` : '');
  const s = shipVal(), tot = t.after + s;
  $('cSub').textContent = zl(t.sub); $('cDiscR').classList.toggle('hidden', !S.disc); if ($('cDiscL')) $('cDiscL').textContent = S.disc ? 'Rabat ' + S.disc.c : ''; $('cDisc').textContent = '−' + zl(t.d); $('cShip').textContent = s ? zl(s) : (+document.querySelector('[name=d]:checked').value > 0 ? '0 zł (gratis od ' + FREE_FROM + ' zł)' : '0 zł'); $('cTot').textContent = zl(tot); $('payT').textContent = 'Zamawiam i płacę ' + zl(tot);
  const P = S.items.filter((i) => i.pers !== false), G = S.items.filter((i) => i.pers === false);
  $('persBox').classList.toggle('hidden', !P.length); $('persList').textContent = P.length === S.items.length ? (P.length > 1 ? 'wszystkie produkty z tego zamówienia' : 'ten produkt') : P.map((i) => i.title).join(', ');
  $('retInfo').classList.toggle('hidden', !G.length); $('retInfo').textContent = G.length ? `Bez personalizacji: ${G.map((i) => i.title).join(', ')} – możesz odstąpić od umowy w ciągu 14 dni od odbioru, bez podania przyczyny.` : '';
}
// tryb produkcyjny: serwer PHP na LH.pl + Stripe Checkout. Bez serwera (podgląd) – symulacja płatności.
let LIVE = null, SERVER = false, TEST = false;
async function live() { if (LIVE !== null) return LIVE; try { const r = await fetch('api/ping.php', { cache: 'no-store' }); const j = await r.json(); SERVER = !!(j && j.ok); LIVE = !!(j && j.ok && j.stripe); TEST = !!(j && j.test); } catch (e) { /* na aiprints.pl nigdy nie pokazujemy płatności demo – przy błędzie sprawdzenia i tak idziemy do Stripe (serwer sam zgłosi błąd) */ const prod = !/^(localhost|127\.|0\.0\.0\.0)/.test(location.hostname); SERVER = prod; LIVE = prod; } return LIVE; }
// paragon albo faktura na firmę – dane do faktury (NIP, nazwa, adres); api/nip.php pobiera je z wykazu VAT (MF)
const isFv = () => { const r = document.querySelector('[name=doc]:checked'); return !!r && r.value === 'faktura'; };
function nipOk(n) { if (!/^\d{10}$/.test(n)) return false; const w = [6, 5, 7, 2, 3, 4, 5, 6, 7]; return w.reduce((a, x, i) => a + x * +n[i], 0) % 11 === +n[9]; }
const invVal = () => ({ nip: $('nip').value.replace(/\D/g, ''), firm: $('firm').value.trim(), street: $('fStreet').value.trim(), zip: $('fZip').value.trim(), city: $('fCity').value.trim() });
function invData() { return isFv() ? { doc: 'faktura', inv: invVal() } : { doc: 'paragon' }; }
function invCheck() { if (!isFv()) { $('invErr').classList.add('hidden'); return true; } const v = invVal(); const ok = nipOk(v.nip) && v.firm && v.street && v.city && /^\d{2}-\d{3}$/.test(v.zip); $('invErr').classList.toggle('hidden', !!ok); return !!ok; }
async function goStripe(em) {
  window.ev && ev('pay');
  const att = {}; for (const [ix, i] of S.items.entries()) { if (i.design) att[ix] = { design: await idbGet(i.design) }; if (i.files) att[ix] = { ...(att[ix] || {}), files: await idbGet(i.files) }; }
  const d = document.querySelector('[name=d]:checked');
  const body = { email: em, name: $('cName').value.trim(), phone: $('cTel').value.trim(), delivery: d.value, deliveryName: d.closest('label').querySelector('b').textContent, locker: ($('lk').value || '').trim().toUpperCase(), ...invData(), code: S.disc ? S.disc.c : '', add: { box: !!(S.add.box && boxN()), card: !!(S.add.card && boxable()) },
    items: S.items.map((i) => ({ slug: i.slug, opt: i.opt || null, sides: i.sides || null, w: i.w || null, h: i.h || null, qty: i.qty, title: i.title, lines: i.lines, text: i.text || '', notes: i.notes || '', pers: i.pers !== false, img: i.img, ...(i.p3d ? { p3d: i.p3d } : {}) })), att, consent: { tos: true, pers: $('pers').checked, news: !!($('news') && $('news').checked) } };
  const r = await fetch('api/checkout.php', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) });
  const j = await r.json().catch(() => ({})); if (!r.ok || !j.url) throw new Error(j.error || 'Nie udało się rozpocząć płatności');
  try { const O = JSON.parse(localStorage.getItem('aiprints-orders') || '[]'); O.unshift({ no: j.no, date: new Date().toISOString(), email: em, items: S.items.map((i) => ({ title: i.title, lines: i.lines, img: i.img, qty: i.qty, price: i.price, pers: i.pers !== false, ...(i.upl ? { upl: i.upl } : {}) })), sub: j.sub, ship: j.ship, total: j.total, pay: 'stripe', delivery: body.deliveryName, status: S.items.some((i) => i.pers !== false) ? 0 : 2, pending: true }); localStorage.setItem('aiprints-orders', JSON.stringify(O)); localStorage.setItem('aiprints-session', em); } catch (e) { }
  location.href = j.url;
}
export function openCo() { try { const t0 = totals(); window.track && track('InitiateCheckout', { value: t0.after, ids: S.items.map((i) => i.slug), n: S.items.reduce((a, i) => a + i.qty, 0) }); } catch (e) { } const b = document.getElementById('brk'); $('coBrk').classList.toggle('hidden', !b || !wPrzerwie(dzis(), b.dataset)); /* komunikat o przerwie tylko w czasie przerwy */ $('co').classList.add('on'); $('coForm').classList.remove('hidden'); $('ok').classList.add('hidden'); lenis && lenis.stop(); document.body.style.overflow = 'hidden'; renderCo(); $('co').scrollTop = 0; live().then((on) => { $('testBadge').classList.toggle('hidden', SERVER && !TEST); if (SERVER && !on) { $('liveNote').classList.remove('hidden'); $('liveNote').innerHTML = 'Płatności online uruchamiamy w ciągu kilku dni. Do tego czasu zamów mailem: <b>kontakt@aiprints.pl</b> lub telefonicznie: <b>609 040 274</b> – odpowiemy z podsumowaniem i numerem konta.'; $('demoPay').classList.add('hidden'); $('walletRow').classList.add('hidden'); $('pay').disabled = true; $('pay').style.opacity = .4; return; } $('liveNote').classList.toggle('hidden', !on); $('demoPay').classList.toggle('hidden', on); $('walletRow').classList.toggle('hidden', on); }); }
function closeCo() { $('co').classList.remove('on'); document.body.style.overflow = ''; lenis && lenis.start(); }

export function initCart(opts) {
  lenis = opts.lenis; toastFn = opts.toast;
  $('cartBtn').onclick = () => $('drawer').classList.contains('on') ? closeCart() : openCart(); addEventListener('keydown', (e) => { if (e.key === 'Escape') closeCart(); }); $('close').onclick = closeCart; $('scrim').onclick = closeCart;
  $('toCo').onclick = () => { if (S.items.length) { closeCart(); openCo(); } };
  // wyszukiwarka paczkomatów (api/paczkomaty.php → InPost ShipX); kod zawsze można wpisać ręcznie
  const lkFind = async (qs) => { const R = $('lkR'); R.innerHTML = '<p class="text-[12.5px] text-[#697386]">Szukam…</p>';
    try { const r = await fetch('api/paczkomaty.php?' + qs, { cache: 'no-store' }); const j = await r.json(); if (!r.ok) throw new Error(j.error || '');
      R.innerHTML = j.items.length ? j.items.map((x) => `<button type="button" data-lk="${x.name}" class="text-left rounded-lg border border-[#d5dbe1] bg-white px-3 py-2 text-[13px] hover:border-[#635bff]"><b>${x.name}</b>${x.km != null ? ` · ${String(x.km).replace('.', ',')} km` : ''}<span class="block text-[12px] text-[#697386]">${x.addr}${x.desc ? ' – ' + x.desc : ''}</span></button>`).join('') : '<p class="text-[12.5px] text-[#697386]">Nic nie znalazłem – spróbuj innego kodu pocztowego.</p>';
      R.querySelectorAll('[data-lk]').forEach((b) => b.onclick = () => { $('lk').value = b.dataset.lk; R.innerHTML = `<p class="text-[12.5px] text-emerald-700">✓ Wybrany paczkomat: <b>${b.dataset.lk}</b></p>`; });
    } catch (e) { R.innerHTML = `<p class="text-[12.5px] text-[#df1b41]">${(e && e.message) || 'Wyszukiwarka nie odpowiada'} – wpisz kod ręcznie.</p>`; } };
  if ($('lkS')) { $('lkS').onclick = () => { const q = $('lkQ').value.trim(); if (q) lkFind('q=' + encodeURIComponent(q)); }; $('lkQ').addEventListener('keydown', (e) => { if (e.key === 'Enter') { e.preventDefault(); $('lkS').click(); } });
    $('lkG').onclick = () => { if (!navigator.geolocation) return; $('lkR').innerHTML = '<p class="text-[12.5px] text-[#697386]">Sprawdzam położenie…</p>'; navigator.geolocation.getCurrentPosition((p) => lkFind('ll=' + p.coords.latitude.toFixed(5) + ',' + p.coords.longitude.toFixed(5)), () => { $('lkR').innerHTML = '<p class="text-[12.5px] text-[#697386]">Brak dostępu do położenia – wpisz kod pocztowy.</p>'; }, { timeout: 8000 }); }; }
  // dokument zakupu: paragon / faktura (+ pobieranie danych po NIP)
  if ($('invBox')) {
    try { const v = JSON.parse(localStorage.getItem('aiprints-inv') || 'null'); if (v && v.nip) { $('nip').value = v.nip; $('firm').value = v.firm || ''; $('fStreet').value = v.street || ''; $('fZip').value = v.zip || ''; $('fCity').value = v.city || ''; } } catch (e) { }
    $$('[name=doc]').forEach((r) => r.onchange = () => { $('invBox').classList.toggle('hidden', !isFv()); if (isFv() && !$('nip').value) $('nip').focus(); });
    const msg = (t, c) => { $('nipMsg').textContent = t; $('nipMsg').className = 'text-[12.5px] mt-1.5 ' + (c || 'text-[#697386]'); };
    $('nipGet').onclick = async () => { const n = $('nip').value.replace(/\D/g, ''); if (!nipOk(n)) { msg('Sprawdź NIP – powinien mieć 10 cyfr (np. 626-257-96-94).', 'text-[#df1b41]'); return; }
      msg('Szukam firmy…'); $('nipGet').disabled = true;
      try { const r = await fetch('api/nip.php?nip=' + n, { cache: 'no-store' }); const j = await r.json().catch(() => ({})); if (!r.ok) throw new Error(j.error || 'Nie udało się pobrać danych');
        $('nip').value = n; $('firm').value = j.name || ''; $('fStreet').value = j.street || ''; $('fZip').value = j.zip || ''; $('fCity').value = j.city || '';
        msg('✓ Dane pobrane z wykazu podatników VAT' + (j.vat && j.vat !== 'Czynny' ? ' (status VAT: ' + j.vat + ')' : '') + ' – sprawdź i popraw, jeśli trzeba.', 'text-emerald-700'); invCheck();
      } catch (e) { msg((e && e.message) || 'Rejestr nie odpowiada – wpisz dane ręcznie.', 'text-[#df1b41]'); $('firm').focus(); }
      $('nipGet').disabled = false; };
    $('nip').addEventListener('keydown', (e) => { if (e.key === 'Enter') { e.preventDefault(); $('nipGet').click(); } });
    $('fZip').addEventListener('input', (e) => { const d = e.target.value.replace(/\D/g, '').slice(0, 5); e.target.value = d.length > 2 ? d.slice(0, 2) + '-' + d.slice(2) : d; });
  }
  $('coBack').onclick = closeCo; $('again').onclick = closeCo;
  $$('[name=d]').forEach((r) => r.onchange = () => renderCo());
  let pm = 'blik';
  $$('#co [data-p]').forEach((b) => b.onclick = () => { pm = b.dataset.p; $$('#co [data-p]').forEach((x) => x.setAttribute('aria-pressed', String(x === b))); $$('.pane').forEach((p) => p.classList.toggle('hidden', p.id !== 'p-' + pm)); });
  $('blik').addEventListener('input', (e) => { e.target.value = e.target.value.replace(/\D/g, '').slice(0, 6); });
  $$('[data-x]').forEach((b) => b.onclick = () => pay('wallet'));
  $('pay').onclick = () => pay(pm);
  function pay(m) {
    const em = $('em').value.trim(); let bad = false;
    const emOk = /^\S+@\S+\.\S+$/.test(em) || m === 'wallet'; $('emErr').classList.toggle('hidden', emOk); if (!emOk) bad = true;
    $('tosErr').classList.toggle('hidden', $('tos').checked); if (!$('tos').checked) bad = true;
    if ($('invBox') && !invCheck()) { bad = true; $('invBox').scrollIntoView({ block: 'center', behavior: 'smooth' }); }
    if ($('invBox') && isFv() && !bad) try { localStorage.setItem('aiprints-inv', JSON.stringify(invVal())); } catch (e) { }
    const needP = !$('persBox').classList.contains('hidden'); $('persErr').classList.toggle('hidden', !needP || $('pers').checked); if (needP && !$('pers').checked) bad = true;
    if (LIVE) { if (bad) return; $('pay').disabled = true; $('spin').classList.remove('hidden'); $('payT').textContent = 'Przekierowuję do płatności…'; goStripe(em).catch((e) => { $('pay').disabled = false; $('spin').classList.add('hidden'); renderCo(); toastFn(e.message); }); return; }
    if (m === 'blik') { const ok = /^\d{6}$/.test($('blik').value); $('blErr').classList.toggle('hidden', ok); if (!ok) bad = true; }
    if (bad) return;
    $('pay').disabled = true; $('spin').classList.remove('hidden'); $('payT').textContent = m === 'blik' ? 'Potwierdź w aplikacji banku…' : 'Przetwarzanie…';
    setTimeout(() => {
      $('pay').disabled = false; $('spin').classList.add('hidden'); $('coForm').classList.add('hidden'); $('ok').classList.remove('hidden');
      const no = 'AP-' + (26000 + Math.floor(Math.random() * 900)); const t = totals(); const sh = shipVal();
      $('ordNo').textContent = '#' + no; $('ordEm').textContent = em || 'Twój e-mail'; $('co').scrollTop = 0;
      try { const O = JSON.parse(localStorage.getItem('aiprints-orders') || '[]'); O.unshift({ no, date: new Date().toISOString(), email: em, items: S.items.map((i) => ({ title: i.title, lines: i.lines, img: i.img, qty: i.qty, price: i.price, pers: i.pers !== false, ...(i.design ? { design: i.design } : {}) })), sub: t.after, ship: sh, total: t.after + sh, pay: m, delivery: document.querySelector('[name=d]:checked').closest('label').querySelector('b').textContent, status: 0 }); localStorage.setItem('aiprints-orders', JSON.stringify(O)); if (em) localStorage.setItem('aiprints-session', em); } catch (e) { }
      const lk = document.getElementById('ordLink'); if (lk) lk.href = 'konto.html#zamowienie/' + no;
      S.items.length = 0; S.add = { box: false, card: false, exp: false }; S.disc = false; save(); renderCart();
      gsap.from('#ok', { y: 20, opacity: 0, duration: .6, ease: 'expo.out' });
    }, m === 'blik' ? 2600 : 1700);
  }
  renderCart();
  if (/platnosc=anulowana/.test(location.search)) { toastFn('Płatność anulowana – Twój koszyk czeka'); openCart(); }
}
