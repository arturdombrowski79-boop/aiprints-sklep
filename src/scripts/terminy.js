// Terminy realizacji i komunikaty o przerwie – jedno miejsce dla karty produktu, kasy i testu (tools/test-terminy.mjs).
// Daty liczymy wg czasu polskiego (Europe/Warsaw), nie UTC.
export const dzis = (now = new Date()) => new Intl.DateTimeFormat('sv-SE', { timeZone: 'Europe/Warsaw' }).format(now);
const D = (iso) => new Date(iso + 'T12:00:00Z');
const I = (d) => d.toISOString().slice(0, 10);
export const wPrzerwie = (iso, B) => !!(B && B.from && iso >= B.from && iso <= B.to);
// n dni roboczych po dacie iso (bez weekendów i bez dni przerwy)
export function dodajRobocze(iso, n, B) { let d = D(iso); while (n > 0) { d.setUTCDate(d.getUTCDate() + 1); const w = d.getUTCDay(), s = I(d); if (w && w < 6 && !wPrzerwie(s, B)) n--; } return I(d); }
export const fmt = (iso) => D(iso).toLocaleDateString('pl-PL', { day: 'numeric', month: 'long', timeZone: 'UTC' });
const krotko = (iso) => { const [, m, d] = iso.split('-'); return `${+d}.${m}`; };
// Dni robocze: ready – wysyłka 1–3; files – 2–7; personalizowane – podgląd 2, wysyłka 7–12
export const DNI = { ready: [1, 3], files: [2, 7], gift: [7, 12], video: [1, 5] }; // video – montaż filmu, gotowy plik linkiem
export function termin(kind, today, B, X) {
  const [a, b] = DNI[kind] || DNI.gift; let od = dodajRobocze(today, a, B), doo = dodajRobocze(today, b, B);
  // gotowe prezenty zamówione do X.to wysyłamy przed przerwą (obietnica „przed świętami”)
  if (kind === 'ready' && X && today <= X.to && B && B.from && doo >= B.from) { let d = D(B.from); do d.setUTCDate(d.getUTCDate() - 1); while (!d.getUTCDay() || d.getUTCDay() === 6); doo = I(d); if (od > doo) od = doo; }
  // personalizowane zamówione do X.pers – wysyłka najpóźniej w ostatni dzień roboczy przed przerwą (nie dotyczy usług elektronicznych – video)
  let przed = false;
  if (kind !== 'ready' && kind !== 'video' && X && X.pers && today <= X.pers && B && B.from && doo >= B.from) { let d = D(B.from); do d.setUTCDate(d.getUTCDate() - 1); while (!d.getUTCDay() || d.getUTCDay() === 6); doo = I(d); if (od > doo) od = doo; przed = true; }
  const r = { od, do: doo, podglad: kind in DNI && kind !== 'gift' ? null : dodajRobocze(today, 2, B), xmas: kind === 'ready' && X && today <= X.to, przerwa: !!(B && B.from && today <= B.to && doo >= B.from) };
  const zakres = przed ? `do <b>${fmt(doo)}</b>` : od === doo ? `<b>${fmt(od)}</b>` : `<b>${fmt(od)}–${fmt(doo)}</b>`;
  const ok = przed ? '' : 'ok. ';
  let h = kind === 'ready' ? `Zamówisz dziś → wysyłka ${ok}${zakres}` : kind === 'files' ? `Zamówisz dziś i wyślesz pliki → wysyłka ${ok}${zakres}` : kind === 'video' ? `Wyślesz nagrania dziś → gotowy film (link do pobrania) ${ok}${zakres}` : `Zamówisz dziś → podgląd do <b>${fmt(r.podglad)}</b>, wysyłka ${ok}${zakres}`;
  if (r.xmas) h += `<span class="block font-semibold text-acc mt-0.5">Zamów do ${X.label} – wyślemy przed świętami</span>`;
  if (przed) h += `<span class="block text-[12.5px] text-mute mt-0.5">Ten termin dotyczy zamówień złożonych do ${fmt(X.pers)}.</span>`;
  if (r.przerwa) h += `<span class="block text-[12.5px] text-mute mt-0.5">Termin uwzględnia przerwę w pracowni ${krotko(B.from)}–${krotko(B.to)}.</span>`;
  r.html = h; return r;
}
