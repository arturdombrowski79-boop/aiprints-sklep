// Zdjęcia i rolki dla lokali – prezentacja 16:9 (TV) i film 9:16 (do wysłania klientowi).
// Czysta funkcja czasu: window.seek(t) maluje klatkę t. Sceny w sekundach (lektor), muzyka na siatce beats.json.
// Format 9x16 gra osobny, krótszy scenariusz (PHONE), 16x9 – pełny (TV). Teksty lektora: docs/vo.json.
import * as M from './lib/motion.js';
import { TV, PHONE, SLOTS } from './timeline.js';

const { W, H, FORMAT, E, prog, lerp, clamp, springU, SPRING, font, layout, glyph, text, fill, cover, rrect, hash01, mix } = M;
const P = FORMAT.portrait;
const C = { bg: '#100E13', bg2: '#1B1820', card: '#211D27', line: '#2E2935', ink: '#FFFFFF', mute: '#A49DAA', mag: '#EC008C', cyan: '#00A2DE', yel: '#FFD400', green: '#2BC48A' };
const D = 'Display', UI = 'UI';
const fD = (s) => font(s, 400, D), fU = (s, w = 600) => font(s, w, UI);
const SC = P ? PHONE : TV;

// ------------------------------------------------------------------ helpers
const sp = (t, t0, cfg = SPRING.gentle) => M.spring(t - t0, cfg);           // spring in seconds
const ein = (t, a, b, e = E.outCubic) => e(prog(t, a, b));
function glow(ctx, x, y, r, col, a) {
  const g = ctx.createRadialGradient(x, y, 0, x, y, r);
  g.addColorStop(0, col + Math.round(a * 255).toString(16).padStart(2, '0')); g.addColorStop(1, col + '00');
  ctx.fillStyle = g; ctx.fillRect(x - r, y - r, 2 * r, 2 * r);
}
function bg(ctx, t, tone = 0) {
  fill(ctx, C.bg);
  glow(ctx, W * (0.12 + 0.04 * Math.sin(t * 0.21)), H * (0.1 + 0.05 * Math.cos(t * 0.17)), Math.max(W, H) * 0.55, C.mag, 0.16);
  glow(ctx, W * (0.92 + 0.03 * Math.cos(t * 0.19)), H * (0.95 + 0.04 * Math.sin(t * 0.23)), Math.max(W, H) * 0.5, C.cyan, 0.12);
}
function wrap(ctx, str, f, maxW) {
  ctx.font = f; const words = str.split(' '); const lines = []; let cur = '';
  for (const w of words) { const s = cur ? cur + ' ' + w : w; if (ctx.measureText(s).width > maxW && cur) { lines.push(cur); cur = w; } else cur = s; }
  if (cur) lines.push(cur); return lines;
}
function para(ctx, str, x, y, f, col, maxW, lh, align = 'left', a = 1) {
  const L = wrap(ctx, str, f, maxW); ctx.globalAlpha = a;
  L.forEach((l, i) => text(ctx, l, x, y + i * lh, f, col, align)); ctx.globalAlpha = 1; return L.length;
}
// słowa wjeżdżają od dołu jedno po drugim (maska linii)
function rise(ctx, str, x, y, f, col, t, t0, { align = 'left', step = 0.06, track = 0 } = {}) {
  const L = layout(ctx, str, f, track); let x0 = align === 'center' ? x - L.width / 2 : align === 'right' ? x - L.width : x;
  const words = str.split(' '); let gi = 0;
  ctx.save(); ctx.beginPath(); ctx.rect(0, y - L.asc * 1.5, W, L.asc * 1.5 + L.desc + 16); ctx.clip();
  words.forEach((w, wi) => {
    const k = sp(t, t0 + wi * step, SPRING.snappy);
    for (const ch of w) { const g = L.glyphs[gi++]; if (k > 0) glyph(ctx, ch, x0 + g.cx, y + (1 - k) * L.asc * 1.4, f, col, 1, 1, 0, 0); }
    gi++; // spacja
  });
  ctx.restore(); return L.width;
}
function chip(ctx, str, x, y, { bgc = C.mag, col = '#fff', size = 26, a = 1, align = 'left' } = {}) {
  const f = fU(size, 700); ctx.font = f; const w = ctx.measureText(str).width + size * 1.1, h = size * 1.75;
  const xx = align === 'center' ? x - w / 2 : align === 'right' ? x - w : x;
  ctx.globalAlpha = a; rrect(ctx, xx, y, w, h, h / 2); ctx.fillStyle = bgc; ctx.fill();
  text(ctx, str, xx + w / 2, y + h * 0.68, f, col, 'center'); ctx.globalAlpha = 1; return w;
}
// Zdjęcie albo (gdy pliku jeszcze nie ma) zastępcze zdjęcie z listy FALL.
const FALL = { food1: 'cafe', food2: 'coffee', food3: 'cafe', food4: 'coffee', dark: null, salon: 'rollup', bts: 'uv', drone: null, interior: 'cafe' };
function photo(ctx, IMG, key, x, y, w, h, o = {}) {
  let im = IMG[key]; if (!im && FALL[key]) im = IMG[FALL[key]];
  if (im) { cover(ctx, im, x, y, w, h, o); return true; }
  ctx.save(); rrect(ctx, x, y, w, h, o.radius || 0); ctx.clip();
  const g = ctx.createLinearGradient(x, y, x + w, y + h); g.addColorStop(0, '#3a2a22'); g.addColorStop(1, '#17110e'); ctx.fillStyle = g; ctx.fillRect(x, y, w, h);
  ctx.restore(); return false;
}
function tag(ctx, x, y, a = 1) { chip(ctx, 'przykład', x, y, { bgc: 'rgba(0,0,0,0.55)', size: P ? 22 : 18, a }); }
function stars(ctx, x, y, n, size, col = C.yel) {
  ctx.font = fU(size, 700); ctx.fillStyle = col; ctx.textAlign = 'left'; ctx.fillText('★★★★★'.slice(0, n), x, y);
}
// Telefon: ramka + ekran (clip); body(ctx, sx, sy, sw, sh) rysuje zawartość ekranu.
function phone(ctx, x, y, w, h, body, { shadow = true } = {}) {
  const r = w * 0.13, b = w * 0.035;
  ctx.save();
  if (shadow) { ctx.shadowColor = 'rgba(0,0,0,0.55)'; ctx.shadowBlur = 50; ctx.shadowOffsetY = 20; }
  rrect(ctx, x, y, w, h, r); ctx.fillStyle = '#0a0a0c'; ctx.fill(); ctx.restore();
  ctx.save(); rrect(ctx, x, y, w, h, r); ctx.strokeStyle = '#3a3640'; ctx.lineWidth = 2; ctx.stroke(); ctx.restore();
  const sx = x + b, sy = y + b, sw = w - 2 * b, sh = h - 2 * b;
  ctx.save(); rrect(ctx, sx, sy, sw, sh, r - b); ctx.clip(); body(ctx, sx, sy, sw, sh); ctx.restore();
  rrect(ctx, x + w / 2 - w * 0.14, y + b + 8, w * 0.28, w * 0.07, w * 0.035); ctx.fillStyle = '#0a0a0c'; ctx.fill();
}
function logo(ctx, IMG, x, y, w, a = 1) { const im = IMG.logo; if (!im) return; ctx.globalAlpha = a; ctx.drawImage(im, x, y, w, w * im.height / im.width); ctx.globalAlpha = 1; }

// ------------------------------------------------------------------ ikony (linie)
function icon(ctx, kind, cx, cy, s, t, col = '#fff') {
  ctx.save(); ctx.translate(cx, cy); ctx.strokeStyle = col; ctx.fillStyle = col; ctx.lineWidth = s * 0.06; ctx.lineJoin = ctx.lineCap = 'round';
  if (kind === 'camera') {
    rrect(ctx, -s * 0.5, -s * 0.28, s, s * 0.62, s * 0.1); ctx.stroke();
    ctx.strokeRect(-s * 0.36, -s * 0.4, s * 0.22, s * 0.12);
    ctx.beginPath(); ctx.arc(s * 0.04, s * 0.03, s * 0.2, 0, M.TAU); ctx.stroke();
    ctx.beginPath(); ctx.arc(s * 0.04, s * 0.03, s * 0.09 + s * 0.02 * Math.sin(t * 3), 0, M.TAU); ctx.stroke();
  } else if (kind === 'gimbal') {
    ctx.beginPath(); ctx.moveTo(0, s * 0.5); ctx.lineTo(0, s * 0.05); ctx.stroke();
    rrect(ctx, -s * 0.08, s * 0.1, s * 0.16, s * 0.42, s * 0.06); ctx.stroke();
    const a = 0.15 * Math.sin(t * 1.4);
    ctx.rotate(a); ctx.beginPath(); ctx.moveTo(0, s * 0.05); ctx.lineTo(0, -s * 0.12); ctx.lineTo(s * 0.3, -s * 0.12); ctx.stroke();
    rrect(ctx, -s * 0.12, -s * 0.48, s * 0.42, s * 0.3, s * 0.05); ctx.stroke();
  } else if (kind === 'mic') {
    rrect(ctx, -s * 0.16, -s * 0.46, s * 0.32, s * 0.56, s * 0.16); ctx.stroke();
    ctx.beginPath(); ctx.arc(0, -s * 0.05, s * 0.3, 0.1 * Math.PI, 0.9 * Math.PI); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(0, s * 0.25); ctx.lineTo(0, s * 0.45); ctx.moveTo(-s * 0.16, s * 0.45); ctx.lineTo(s * 0.16, s * 0.45); ctx.stroke();
    for (let i = 1; i <= 2; i++) { const p = (t * 0.8 + i * 0.5) % 1; ctx.globalAlpha = 1 - p; ctx.beginPath(); ctx.arc(0, -s * 0.2, s * (0.45 + p * 0.25), -0.35 * Math.PI, -0.65 * Math.PI, true); ctx.stroke(); }
    ctx.globalAlpha = 1;
  } else if (kind === 'drone') {
    ctx.translate(0, Math.sin(t * 2) * s * 0.04);
    rrect(ctx, -s * 0.14, -s * 0.1, s * 0.28, s * 0.2, s * 0.06); ctx.stroke();
    for (const [dx, dy] of [[-1, -1], [1, -1], [-1, 1], [1, 1]]) {
      ctx.beginPath(); ctx.moveTo(dx * s * 0.1, dy * s * 0.07); ctx.lineTo(dx * s * 0.34, dy * s * 0.26); ctx.stroke();
      ctx.save(); ctx.translate(dx * s * 0.34, dy * s * 0.26); ctx.rotate(t * 18 * dx);
      ctx.beginPath(); ctx.moveTo(-s * 0.15, 0); ctx.lineTo(s * 0.15, 0); ctx.stroke(); ctx.restore();
      ctx.beginPath(); ctx.arc(dx * s * 0.34, dy * s * 0.26, s * 0.03, 0, M.TAU); ctx.fill();
    }
  } else if (kind === 'lock') {
    rrect(ctx, -s * 0.3, -s * 0.05, s * 0.6, s * 0.45, s * 0.08); ctx.stroke();
    ctx.beginPath(); ctx.arc(0, -s * 0.05, s * 0.2, Math.PI, 0); ctx.stroke();
  } else if (kind === 'pin') {
    ctx.beginPath(); ctx.arc(0, -s * 0.15, s * 0.25, Math.PI * 0.85, Math.PI * 2.15); ctx.lineTo(0, s * 0.45); ctx.closePath(); ctx.fill();
    ctx.fillStyle = C.bg; ctx.beginPath(); ctx.arc(0, -s * 0.15, s * 0.1, 0, M.TAU); ctx.fill();
  }
  ctx.restore();
}

// ------------------------------------------------------------------ makiety (generyczne, bez logo platform)
// Profil lokalu w telefonie: siatka postów; good=true – nowe zdjęcia, false – ciemne, stare.
function profile(ctx, IMG, sx, sy, sw, sh, good, t, name) {
  ctx.fillStyle = good ? '#fff' : '#f2f0ee'; ctx.fillRect(sx, sy, sw, sh);
  const u = sw / 100, top = sy + 12 * u;
  ctx.fillStyle = good ? C.mag : '#bbb'; ctx.beginPath(); ctx.arc(sx + 13 * u, top + 9 * u, 8.5 * u, 0, M.TAU); ctx.fill();
  text(ctx, name, sx + 26 * u, top + 7 * u, fU(5.2 * u, 700), '#111');
  text(ctx, good ? '128 postów · nowy dziś' : '23 posty · ostatni 3 mies. temu', sx + 26 * u, top + 13 * u, fU(3.8 * u, 500), good ? '#555' : '#c0392b');
  const g = 0.8 * u, cw = (sw - 2 * g) / 3, y0 = top + 24 * u;
  const keys = good ? ['food1', 'coffee', 'food2', 'interior', 'food3', 'salon', 'food4', 'cafe', 'food1'] : [];
  for (let i = 0; i < 9; i++) {
    const x = sx + (i % 3) * (cw + g), y = y0 + Math.floor(i / 3) * (cw + g);
    if (good) { photo(ctx, IMG, keys[i], x, y, cw, cw, { zoom: 1.1 + 0.1 * hash01(i, 4) }); }
    else {
      const k = hash01(i, 9); ctx.fillStyle = mix('#2b2420', '#4a4038', k); ctx.fillRect(x, y, cw, cw);
      ctx.fillStyle = 'rgba(255,220,150,0.10)'; ctx.beginPath(); ctx.ellipse(x + cw * (0.4 + 0.2 * k), y + cw * 0.6, cw * 0.28, cw * 0.18, 0, 0, M.TAU); ctx.fill();
    }
  }
}
// Karta lokalu w mapach (bez logo Google).
function placeCard(ctx, IMG, x, y, w, { name, rating, n, good, open = 'Otwarte do 22:00', a = 1, hi = 0 }) {
  ctx.save(); ctx.globalAlpha = a;
  const h = w * 0.36; rrect(ctx, x, y, w, h, 22); ctx.fillStyle = '#fff'; ctx.fill();
  if (hi > 0) { ctx.lineWidth = 6; ctx.strokeStyle = C.mag; ctx.globalAlpha = a * hi; ctx.stroke(); ctx.globalAlpha = a; }
  const ph = h - 28, pw = ph * 1.25;
  if (good) photo(ctx, IMG, 'food1', x + 14, y + 14, pw, ph, { radius: 14 });
  else { rrect(ctx, x + 14, y + 14, pw, ph, 14); ctx.fillStyle = '#e6e3e0'; ctx.fill(); text(ctx, 'brak zdjęć', x + 14 + pw / 2, y + 14 + ph / 2 + 8, fU(w * 0.03, 600), '#999', 'center'); }
  const tx = x + pw + 36, s = w / 600;
  text(ctx, name, tx, y + 52 * s, fU(30 * s, 700), '#111');
  text(ctx, rating.toFixed(1).replace('.', ','), tx, y + 94 * s, fU(26 * s, 700), '#111');
  stars(ctx, tx + 46 * s, y + 94 * s, Math.round(rating), 24 * s, '#f5a623');
  text(ctx, `(${n})`, tx + 186 * s, y + 94 * s, fU(22 * s, 500), '#777');
  text(ctx, good ? open : 'Godziny: brak informacji', tx, y + 134 * s, fU(22 * s, 600), good ? '#188038' : '#999');
  if (good) chip(ctx, 'Wpis: nowe danie tygodnia', tx, y + 154 * s, { bgc: '#fde3f2', col: C.mag, size: 18 * s });
  ctx.restore();
}

// ------------------------------------------------------------------ napisy (z docs/vo.json, ułożone w timeline.js)
function subtitles(ctx, t) {
  const cur = SC.find((s) => t >= s.t0 && t < s.t0 + s.d); if (!cur || !cur.subs) return;
  const lt = t - cur.t0; const s = cur.subs.find((x) => lt >= x.a && lt < x.b); if (!s) return;
  const size = P ? 44 : 38, f = fU(size, 600), maxW = P ? W - 140 : 1500;
  const L = wrap(ctx, s.s, f, maxW); const lh = size * 1.3;
  const y0 = P ? H - 330 - (L.length - 1) * lh : H - 58 - (L.length - 1) * lh;
  const a = Math.min(ein(lt, s.a, s.a + 0.15), 1 - ein(lt, s.b - 0.12, s.b));
  ctx.font = f; const wmax = Math.max(...L.map((l) => ctx.measureText(l).width));
  ctx.globalAlpha = a * 0.72; rrect(ctx, W / 2 - wmax / 2 - 26, y0 - size - 12, wmax + 52, L.length * lh + 22, 18); ctx.fillStyle = '#000'; ctx.fill(); ctx.globalAlpha = a;
  L.forEach((l, i) => text(ctx, l, W / 2, y0 + i * lh, f, '#fff', 'center')); ctx.globalAlpha = 1;
}

// ------------------------------------------------------------------ SCENY 16:9
const S = {};
S.hook = (ctx, t, d, IMG) => {
  bg(ctx, t);
  const x = 130;
  rise(ctx, 'Świetna kuchnia.', x, 330, fD(150), C.ink, t, 0.15, { step: 0.12 });
  rise(ctx, 'Piękny salon.', x, 490, fD(150), C.ink, t, 1.5, { step: 0.12 });
  rise(ctx, 'A w internecie… nie widać.', x, 640, fU(64, 700), C.mute, t, 3.3, { step: 0.1 });
  // przekreślenie i odpowiedź
  const k = sp(t, 5.6, SPRING.snappy);
  if (k > 0) { ctx.save(); ctx.globalAlpha = Math.min(1, k); rrect(ctx, x - 10, 700, 900 * Math.min(1, k), 150, 30); ctx.fillStyle = C.mag; ctx.fill(); ctx.restore(); }
  if (t > 5.75) rise(ctx, 'Ja to zmieniam.', x + 30, 805, fU(84, 800), '#fff', t, 5.75, { step: 0.08 });
  // telefon z profilem: szary → kolorowy
  const pk = sp(t, 0.6), px = 1300, py = lerp(H + 50, 110, pk);
  const flip = ein(t, 5.6, 6.3, E.inOutCubic);
  phone(ctx, px, py, 420, 820, (c, sx, sy, sw, sh) => {
    profile(c, IMG, sx, sy, sw, sh, false, t, 'Twój lokal');
    if (flip > 0) { c.save(); c.beginPath(); c.rect(sx, sy, sw, sh * flip); c.clip(); profile(c, IMG, sx, sy, sw, sh, true, t, 'Twój lokal'); c.restore(); }
  });
  if (flip > 0.5) tag(ctx, px + 270, py + 770, ein(t, 6.3, 6.6));
};
S.problem = (ctx, t, d, IMG) => {
  bg(ctx, t);
  rise(ctx, 'Najpierw sprawdzają telefon.', 120, 170, fD(96), C.ink, t, 0.2, { step: 0.08 });
  // nasz telefon: ciemne zdjęcia
  const k1 = sp(t, 0.5), k2 = sp(t, 5.0);
  phone(ctx, 170, lerp(H + 40, 240, k1), 340, 660, (c, sx, sy, sw, sh) => profile(c, IMG, sx, sy, sw, sh, false, t, 'Twój lokal'));
  // karta w mapach – pusta
  placeCard(ctx, IMG, 600, lerp(H + 40, 300, sp(t, 2.6)), 640, { name: 'Twój lokal', rating: 4.1, n: 18, good: false });
  const bad = [['ciemne zdjęcie z kuchni', 1.4], ['ostatni post 3 miesiące temu', 2.4], ['wizytówka bez zdjęć', 3.6]];
  bad.forEach(([s, a], i) => { const p = ein(t, a, a + 0.35); if (p > 0) chip(ctx, '✕  ' + s, 600 + (1 - p) * 40, 580 + i * 70, { bgc: '#3a1520', col: '#ff8fa8', size: 26, a: p }); });
  // lokal obok
  if (k2 > 0) {
    const x = lerp(W + 50, 1350, k2);
    phone(ctx, x, 240, 340, 660, (c, sx, sy, sw, sh) => profile(c, IMG, sx, sy, sw, sh, true, t, 'Lokal obok'));
    tag(ctx, x + 210, 850);
    const tp = ein(t, 7.2, 7.6);
    if (tp > 0) { ctx.globalAlpha = tp; chip(ctx, '✓ wybiera lokal obok', x + 170, 190, { bgc: C.green, size: 28, align: 'center' }); ctx.globalAlpha = 1; }
    // stuknięcie palcem
    const tap = prog(t, 6.6, 7.4); if (tap > 0 && tap < 1) { ctx.strokeStyle = 'rgba(255,255,255,' + (1 - tap) + ')'; ctx.lineWidth = 5; ctx.beginPath(); ctx.arc(x + 190, 520, 20 + tap * 70, 0, M.TAU); ctx.stroke(); }
  }
};
const CITIES = [['Bytom', 18.915, 50.348], ['Chorzów', 18.954, 50.297], ['Świętochłowice', 18.917, 50.292], ['Siemianowice Śl.', 19.03, 50.31], ['Katowice', 19.023, 50.264]];
S.kto = (ctx, t, d, IMG) => {
  bg(ctx, t);
  rise(ctx, 'Dla kogo?', 120, 200, fD(110), C.ink, t, 0.1);
  const items = ['Restauracje', 'Kawiarnie', 'Pizzerie i bistro', 'Cukiernie', 'Salony beauty', 'Fryzjerzy i barberzy', 'Kosmetyczki', 'Gabinety'];
  items.forEach((s, i) => { const p = sp(t, 0.6 + i * 0.32, SPRING.snappy); if (p > 0) chip(ctx, s, 120 + (i % 2) * 380 + (1 - p) * -40, 290 + Math.floor(i / 2) * 96, { bgc: i < 4 ? C.mag : C.cyan, size: 34, a: Math.min(1, p) }); });
  // mapa
  const mx = 1050, my = 170, mw = 720, mh = 720;
  const mk = sp(t, 2.8);
  ctx.save(); ctx.globalAlpha = Math.min(1, mk); rrect(ctx, mx, my, mw, mh, 36); ctx.fillStyle = C.bg2; ctx.fill(); ctx.strokeStyle = C.line; ctx.lineWidth = 2; ctx.stroke();
  ctx.clip();
  for (let i = 0; i < 14; i++) { ctx.strokeStyle = '#262130'; ctx.beginPath(); ctx.moveTo(mx + i * 60, my); ctx.lineTo(mx + i * 60 - 200, my + mh); ctx.stroke(); }
  const X = (lo) => mx + 170 + (lo - 18.9) / (19.05 - 18.9) * (mw - 340), Y = (la) => my + 90 + (50.36 - la) / (50.36 - 50.25) * (mh - 180);
  const ch = CITIES[1];
  CITIES.forEach(([n, lo, la], i) => {
    const p = ein(t, 3.2 + i * 0.35, 3.6 + i * 0.35); if (p <= 0) return;
    if (i !== 1) { ctx.strokeStyle = C.mag + '88'; ctx.setLineDash([10, 10]); ctx.lineWidth = 4; ctx.beginPath(); ctx.moveTo(X(ch[1]), Y(ch[2])); ctx.lineTo(lerp(X(ch[1]), X(lo), p), lerp(Y(ch[2]), Y(la), p)); ctx.stroke(); ctx.setLineDash([]); }
    const pu = ((t - 3.2 - i * 0.35) * 0.7) % 1; ctx.strokeStyle = (i === 1 ? C.mag : C.cyan); ctx.globalAlpha = Math.min(1, mk) * (1 - pu) * p; ctx.lineWidth = 3; ctx.beginPath(); ctx.arc(X(lo), Y(la), 14 + pu * 40, 0, M.TAU); ctx.stroke(); ctx.globalAlpha = Math.min(1, mk);
    ctx.fillStyle = i === 1 ? C.mag : C.cyan; ctx.beginPath(); ctx.arc(X(lo), Y(la), 13 * p, 0, M.TAU); ctx.fill();
    const [ox, oy, al] = [[24, 10, 'left'], [24, 10, 'left'], [0, 52, 'center'], [0, -30, 'center'], [24, 10, 'left']][i];
    text(ctx, n, X(lo) + ox, Y(la) + oy, fU(i === 1 ? 36 : 28, 700), '#fff', al);
  });
  ctx.restore();
  const p = ein(t, 6.5, 7); if (p > 0) chip(ctx, 'Przyjeżdżam do Was – dojazd w cenie', 120, 760, { bgc: '#fff', col: '#111', size: 32, a: p });
};
S.sprzet = (ctx, t, d, IMG) => {
  bg(ctx, t);
  rise(ctx, 'Na miejscu, u Was w lokalu.', 120, 170, fD(92), C.ink, t, 0.1, { step: 0.07 });
  const tiles = [['camera', 'Zdjęcia', 'pełna klatka, 61 Mpx – ostre jak w menu', C.mag, 1.0],
    ['gimbal', 'Wideo z gimbala', 'płynne ujęcia 4K, pion i poziom', C.cyan, 3.6],
    ['mic', 'Czysty dźwięk', 'mikrofony bezprzewodowe', C.yel, 6.4],
    ['drone', 'Dron', 'ogródek i okolica z góry, zgodnie z przepisami', '#fff', 8.6]];
  const tw = 390, gap = 30, x0 = (W - (4 * tw + 3 * gap)) / 2;
  tiles.forEach(([ic, h, s, col, a], i) => {
    const k = sp(t, a); if (k <= 0) return;
    const x = x0 + i * (tw + gap), y = lerp(H, 270, k);
    rrect(ctx, x, y, tw, 520, 30); ctx.fillStyle = C.card; ctx.fill(); ctx.strokeStyle = C.line; ctx.lineWidth = 2; ctx.stroke();
    glow(ctx, x + tw / 2, y + 190, 200, col === '#fff' ? C.mag : col, 0.22);
    icon(ctx, ic, x + tw / 2, y + 190, 170, t, col);
    text(ctx, h, x + 34, y + 380, fU(40, 800), '#fff');
    para(ctx, s, x + 34, y + 428, fU(26, 500), C.mute, tw - 68, 34);
  });
  const p = ein(t, 11.6, 12.1); if (p > 0) chip(ctx, 'Najczęściej przed otwarciem – bez gości w kadrze', W / 2, 840, { bgc: '#fff', col: '#111', size: 30, a: p, align: 'center' });
};
S.rolki = (ctx, t, d, IMG) => {
  bg(ctx, t);
  rise(ctx, 'Rolki: pionowo, krótko, z napisami.', 120, 150, fD(84), C.ink, t, 0.1, { step: 0.06 });
  SLOTS.tv.rolki.forEach((r, i) => {
    const k = sp(t, 0.35 + i * 0.18);
    const y = lerp(H + 60, r.y, k);
    const fw = r.w + 24, fh = r.h + 24;
    phone(ctx, r.x - 12, y - 12, fw, fh, (c, sx, sy, sw, sh) => { const im = IMG['poster-' + r.v]; if (im) cover(c, im, sx, sy, sw, sh); });
    const p = ein(t, 1.2 + i * 0.2, 1.6 + i * 0.2);
    text(ctx, r.label, r.x + r.w / 2, r.y + r.h + 70, fU(30, 700), '#fff', 'center'); ctx.globalAlpha = 1;
    if (p < 1) { /* podpis wjeżdża razem z telefonem */ }
  });
  const p = ein(t, 2.2, 2.6);
  ctx.globalAlpha = p; para(ctx, 'Prawdziwe rolki z naszej pracowni. Dla Was – Wasze dania, wnętrze i ludzie.', 120, 260, fU(28, 500), C.mute, 560, 38); ctx.globalAlpha = 1;
  const items = [['Danie od kuchni do stołu', 2.8], ['Przemiana fryzury', 3.4], ['Kulisy pracy', 4.0], ['Nowość w menu', 4.6], ['15–30 sekund', 5.2]];
  items.forEach(([s, a], i) => { const q = sp(t, a, SPRING.snappy); if (q > 0) chip(ctx, s, 120 + (1 - Math.min(q, 1)) * -30, 360 + i * 82, { bgc: i === 4 ? C.yel : C.card, col: i === 4 ? '#111' : '#fff', size: 30, a: Math.min(1, q) }); });
};
const POSTS = [['food1', 'Nowe danie tygodnia', C.mag], ['coffee', 'Menu dnia · 29 zł', C.cyan], ['food2', 'Wtorki: 2 za 1', C.yel], ['salon', 'Nowa fryzura', C.mag], ['interior', '„Najlepszy żurek w mieście!”', C.cyan], ['food3', 'Kulisy kuchni', C.yel]];
S.posty = (ctx, t, d, IMG) => {
  bg(ctx, t);
  rise(ctx, 'Posty w Waszym stylu.', 120, 170, fD(84), C.ink, t, 0.1);
  const cw = 290, gap = 24, x0 = 830, y0 = 110;
  POSTS.forEach(([k, s, col], i) => {
    const q = sp(t, 0.5 + i * 0.35); if (q <= 0) return;
    const x = x0 + (i % 3) * (cw + gap), y = y0 + Math.floor(i / 3) * (cw + 90 + gap) + (1 - q) * 120;
    ctx.save(); ctx.globalAlpha = Math.min(1, q);
    rrect(ctx, x, y, cw, cw + 90, 20); ctx.fillStyle = '#fff'; ctx.fill();
    photo(ctx, IMG, k, x + 10, y + 10, cw - 20, cw - 20, { radius: 14, zoom: 1.05 + 0.05 * Math.sin(t * 0.4 + i) });
    ctx.fillStyle = col; ctx.fillRect(x + 10, y + cw - 60, cw - 20, 50);
    text(ctx, s, x + 24, y + cw - 26, fU(s.length > 22 ? 19 : 23, 800), col === C.yel ? '#111' : '#fff');
    const lk = ein(t, 3.2 + i * 0.1, 3.6 + i * 0.1);
    if (lk > 0) { ctx.globalAlpha = lk; rrect(ctx, x + cw - 64, y + 20, 44, 44, 12); ctx.fillStyle = '#111'; ctx.fill(); text(ctx, 'logo', x + cw - 42, y + 48, fU(13, 700), '#fff', 'center'); ctx.globalAlpha = Math.min(1, q); }
    text(ctx, '♥ ' + (40 + Math.floor(hash01(i, 3) * 160)), x + 18, y + cw + 34, fU(22, 700), '#111');
    ctx.fillStyle = '#ddd'; ctx.fillRect(x + 18, y + cw + 52, cw - 90, 8); ctx.fillRect(x + 18, y + cw + 66, cw - 140, 8);
    ctx.restore();
  });
  const L = [['Nowe danie, menu dnia', 1.2], ['Promocje i wydarzenia', 1.8], ['Opinie gości', 2.4], ['Spójne kolory i logo', 3.2], ['Gotowy opis i hasztagi', 4.0]];
  L.forEach(([s, a], i) => { const p = ein(t, a, a + 0.35); if (p > 0) { ctx.globalAlpha = p; text(ctx, '✓', 120, 330 + i * 80, fU(38, 800), C.green); text(ctx, s, 175, 330 + i * 80, fU(38, 600), '#fff'); ctx.globalAlpha = 1; } });
  tag(ctx, 830, 925, ein(t, 2, 2.4));
};
// Styczeń 2027: 1.01 to piątek.
const PLAN = [[4, 'R'], [6, 'P'], [8, 'R'], [11, 'P'], [13, 'R'], [15, 'P'], [18, 'P'], [20, 'R'], [22, 'P'], [25, 'R'], [27, 'P'], [29, 'R'], [2, 'P'], [9, 'P'], [16, 'R'], [23, 'P'], [30, 'R'], [12, 'P'], [26, 'P'], [19, 'R']];
S.kalendarz = (ctx, t, d, IMG) => {
  bg(ctx, t);
  rise(ctx, 'Plan na cały miesiąc.', 120, 165, fD(88), C.ink, t, 0.1);
  const cx = 120, cy = 230, cw = 150, chh = 112;
  const k = sp(t, 0.3);
  ctx.save(); ctx.globalAlpha = Math.min(1, k);
  rrect(ctx, cx - 20, cy - 20, cw * 7 + 40, chh * 5 + 110, 28); ctx.fillStyle = C.bg2; ctx.fill();
  text(ctx, 'Styczeń 2027', cx, cy + 34, fU(34, 800), '#fff');
  ['pn', 'wt', 'śr', 'cz', 'pt', 'sb', 'nd'].forEach((s, i) => text(ctx, s, cx + i * cw + 10, cy + 78, fU(22, 600), C.mute));
  const ok = t > 9.0;
  for (let dd = 1; dd <= 31; dd++) {
    const idx = dd + 3, col = idx % 7, row = Math.floor(idx / 7);
    const x = cx + col * cw, y = cy + 92 + row * chh;
    rrect(ctx, x + 4, y + 4, cw - 8, chh - 8, 12); ctx.fillStyle = '#1f1b25'; ctx.fill();
    text(ctx, String(dd), x + 16, y + 34, fU(22, 700), C.mute);
  }
  PLAN.forEach(([dd, ty], i) => {
    const p = sp(t, 1.0 + i * 0.12, SPRING.snappy); if (p <= 0) return;
    const idx = dd + 3, col = idx % 7, row = Math.floor(idx / 7);
    const x = cx + col * cw, y = cy + 92 + row * chh;
    const lab = ty === 'R' ? 'Rolka' : 'Post', c = ty === 'R' ? C.mag : C.cyan;
    ctx.save(); ctx.translate(x + 14, y + 52); ctx.scale(Math.min(p, 1.2), Math.min(p, 1.2));
    rrect(ctx, 0, 0, cw - 30, 40, 10); ctx.fillStyle = c; ctx.fill(); text(ctx, (ok ? '✓ ' : '') + lab, 12, 28, fU(20, 800), '#fff');
    ctx.restore();
    if (ok) text(ctx, '18:30', x + cw - 22, y + 34, fU(18, 600), C.green, 'right');
  });
  ctx.restore();
  // powiadomienie z akceptacją
  const nk = sp(t, 3.4);
  if (nk > 0) {
    const x = lerp(W + 40, 1290, nk), y = 260, w = 520;
    ctx.save(); ctx.shadowColor = 'rgba(0,0,0,.5)'; ctx.shadowBlur = 40; rrect(ctx, x, y, w, 330, 30); ctx.fillStyle = '#fff'; ctx.fill(); ctx.restore();
    text(ctx, 'do 25. dnia miesiąca', x + 32, y + 50, fU(22, 600), '#888');
    text(ctx, 'Plan na styczeń gotowy', x + 32, y + 98, fU(34, 800), '#111');
    text(ctx, '12 postów · 8 rolek · podgląd każdego', x + 32, y + 140, fU(24, 500), '#444');
    const acc = ein(t, 8.6, 9.0);
    rrect(ctx, x + 32, y + 190, 250, 76, 20); ctx.fillStyle = mix(C.mag, C.green, acc); ctx.fill();
    text(ctx, acc > 0.5 ? '✓ Zaakceptowano' : 'Akceptuję', x + 157, y + 238, fU(acc > 0.5 ? 24 : 28, 800), '#fff', 'center');
    rrect(ctx, x + 300, y + 190, 186, 76, 20); ctx.strokeStyle = '#ccc'; ctx.lineWidth = 3; ctx.stroke();
    text(ctx, 'Popraw…', x + 393, y + 238, fU(26, 700), '#444', 'center');
    // kursor
    const cp = ein(t, 7.2, 8.4, E.inOutCubic); if (t > 7 && t < 10.5) {
      const px = lerp(x + 520, x + 170, cp), py = lerp(y + 420, y + 236, cp), click = prog(t, 8.45, 8.9);
      ctx.save(); ctx.translate(px, py); ctx.scale(1 - 0.15 * Math.sin(Math.PI * click), 1 - 0.15 * Math.sin(Math.PI * click));
      ctx.beginPath(); ctx.moveTo(0, 0); ctx.lineTo(0, 46); ctx.lineTo(12, 34); ctx.lineTo(22, 54); ctx.lineTo(30, 50); ctx.lineTo(20, 31); ctx.lineTo(36, 31); ctx.closePath(); ctx.fillStyle = '#111'; ctx.fill(); ctx.strokeStyle = '#fff'; ctx.lineWidth = 3; ctx.stroke(); ctx.restore();
    }
  }
  const ch = [['Instagram', 10.5], ['Facebook', 10.8], ['TikTok', 11.1]];
  ch.forEach(([s, a], i) => { const p = ein(t, a, a + 0.3); if (p > 0) chip(ctx, s, 1290 + i * 175, 640, { bgc: [C.mag, C.cyan, '#fff'][i], col: i === 2 ? '#111' : '#fff', size: 28, a: p }); });
  const lp = ein(t, 13.8, 14.3);
  if (lp > 0) { ctx.globalAlpha = lp; icon(ctx, 'lock', 1320, 790, 70, t, C.yel); para(ctx, 'Bez haseł – dostęp przez konto firmowe, które w każdej chwili możecie odebrać.', 1380, 772, fU(26, 600), '#fff', 430, 34); ctx.globalAlpha = 1; }
};
S.google = (ctx, t, d, IMG) => {
  bg(ctx, t);
  rise(ctx, 'Wizytówka w mapach.', 120, 165, fD(88), C.ink, t, 0.1);
  // pasek wyszukiwania (bez logo)
  const q = 'obiad Chorzów', n = Math.floor(clamp((t - 0.8) / 1.2) * q.length);
  const sk = sp(t, 0.4);
  ctx.save(); ctx.globalAlpha = Math.min(1, sk);
  rrect(ctx, 120, 230, 820, 84, 42); ctx.fillStyle = '#fff'; ctx.fill();
  ctx.strokeStyle = '#999'; ctx.lineWidth = 4; ctx.beginPath(); ctx.arc(170, 268, 14, 0, M.TAU); ctx.moveTo(180, 278); ctx.lineTo(194, 292); ctx.stroke();
  text(ctx, q.slice(0, n) + ((Math.floor(t * 2) % 2 && n < q.length) ? '|' : ''), 215, 284, fU(34, 500), '#111');
  ctx.restore();
  // wyniki: nasz lokal wjeżdża na górę
  const up = ein(t, 4.5, 5.6, E.inOutCubic);
  const rows = [
    { name: 'Bistro przy rynku', rating: 4.3, n: 41, good: false, y: [345, 650] },
    { name: 'Twój lokal', rating: 4.9, n: 126, good: true, y: [650, 345] },
  ];
  rows.forEach((r, i) => { const k = sp(t, 2.2 + i * 0.3); if (k > 0) placeCard(ctx, IMG, 120 + (1 - Math.min(k, 1)) * -80, lerp(r.y[0], r.y[1], up), 780, { ...r, a: Math.min(1, k), hi: r.good ? up : 0 }); });
  tag(ctx, 135, 365 + 0 * up, ein(t, 5.6, 6));
  const L = [['Świeże zdjęcia co miesiąc', 6.2], ['Menu, godziny, usługi', 7.2], ['Wpis co tydzień', 8.2], ['Odpowiedzi na opinie', 9.2]];
  L.forEach(([s, a], i) => { const p = ein(t, a, a + 0.35); if (p > 0) { ctx.globalAlpha = p; icon(ctx, 'pin', 1110, 300 + i * 100, 46, t, [C.mag, C.cyan, C.yel, C.green][i]); text(ctx, s, 1160, 316 + i * 100, fU(40, 700), '#fff'); ctx.globalAlpha = 1; } });
  const rk = sp(t, 10.6);
  if (rk > 0) {
    const x = 1100, y = lerp(H, 720, rk), w = 700;
    rrect(ctx, x, y, w, 210, 24); ctx.fillStyle = '#fff'; ctx.fill();
    stars(ctx, x + 28, y + 50, 5, 28, '#f5a623'); text(ctx, '„Pyszny obiad i miła obsługa!”', x + 200, y + 50, fU(26, 600), '#111');
    rrect(ctx, x + 28, y + 76, w - 56, 108, 16); ctx.fillStyle = '#f3eef7'; ctx.fill();
    text(ctx, 'Odpowiedź właściciela', x + 48, y + 112, fU(20, 800), C.mag);
    text(ctx, 'Dziękujemy! Zapraszamy na nowe menu w piątek.', x + 48, y + 152, fU(24, 500), '#333');
  }
};
const PRINT = [['ltkomplet', 'Numery stolików · LunchTime', 0.4], ['ltkosz', 'Koszulki obsługi · LunchTime', 0.35], ['ltpot', 'Potykacz · LunchTime', 0.35], ['ltmenu', 'Menu na podstawce · LunchTime', 0.22], ['witryna', 'Folie na szyby', 0.5]];
S.druk = (ctx, t, d, IMG) => {
  bg(ctx, t);
  rise(ctx, 'Druk z własnej pracowni.', 120, 165, fD(88), C.ink, t, 0.1);
  const r = SLOTS.tv.druk, k = sp(t, 0.3);
  phone(ctx, r.x - 12, lerp(H + 40, r.y, k) - 12, r.w + 24, r.h + 24, (c, sx, sy, sw, sh) => { const im = IMG['poster-druk']; if (im) cover(c, im, sx, sy, sw, sh); });
  text(ctx, 'Druk dla LunchTime w naszej pracowni · Chorzów', r.x, r.y + r.h + 56, fU(24, 600), C.mute);
  PRINT.forEach(([key, lab, fy], i) => {
    const q = sp(t, 1.2 + i * 0.7); if (q <= 0) return;
    const col = i % 3, row = Math.floor(i / 3), w = 360, h = 270;
    const x = 700 + col * (w + 24) + (row ? (w + 24) / 2 : 0), y = 250 + row * (h + 80) + (1 - Math.min(1, q)) * 80;
    ctx.globalAlpha = Math.min(1, q); photo(ctx, IMG, key, x, y, w, h, { radius: 20, fy, zoom: 1.04 + 0.03 * Math.sin(t * 0.5 + i) });
    if (i < 4) chip(ctx, 'prawdziwa realizacja', x + 14, y + 14, { bgc: C.green, size: 18 });
    text(ctx, lab, x + 4, y + h + 40, fU(i < 4 ? 24 : 28, 700), '#fff'); ctx.globalAlpha = 1;
  });
  const p = ein(t, 5.8, 6.2); if (p > 0) chip(ctx, 'W tym samym stylu co Wasze posty', 1290, 112, { bgc: C.yel, col: '#111', size: 28, a: p });
};
const PKG = [
  ['Start', '890', ['1 wizyta w miesiącu', '8 postów + 4 rolki', 'Instagram i Facebook', 'druk A3 + 100 ulotek A5'], C.cyan],
  ['Lokal na bieżąco', '1290', ['2 wizyty w miesiącu', '12 postów + 8 rolek', '+ TikTok i wizytówka Google', 'druk do 250 zł'], C.mag],
  ['Premium', '1990', ['wizyta co tydzień', '16 postów + 12 rolek', '+ YouTube Shorts', 'dron i film co kwartał'], C.yel],
];
S.pakiety = (ctx, t, d, IMG) => {
  bg(ctx, t);
  rise(ctx, 'Pakiety', 120, 160, fD(96), C.ink, t, 0.1);
  // jednorazowo
  const one = [['Próbka', '89 zł'], ['Sesja zdjęć + rolki', '690 zł'], ['Film o lokalu', '990 zł']];
  text(ctx, 'JEDNORAZOWO', 120, 250, fU(24, 800), C.mute, 'left', 3);
  one.forEach(([a, b], i) => { const p = sp(t, 0.5 + i * 0.25); if (p <= 0) return; ctx.globalAlpha = Math.min(1, p);
    rrect(ctx, 120, 280 + i * 118, 420, 98, 20); ctx.fillStyle = i === 0 ? C.green : C.card; ctx.fill();
    text(ctx, a, 148, 340 + i * 118, fU(30, 700), '#fff'); text(ctx, b, 512, 340 + i * 118, fU(34, 800), '#fff', 'right'); ctx.globalAlpha = 1; });
  text(ctx, 'ABONAMENT MIESIĘCZNY', 620, 250, fU(24, 800), C.mute, 'left', 3);
  PKG.forEach(([n, pr, L, col], i) => {
    const k = sp(t, [3.6, 5.6, 8.4][i]); if (k <= 0) return;
    const w = 370, x = 620 + i * (w + 26), y = lerp(H, 280, k), h = 560;
    rrect(ctx, x, y, w, h, 28); ctx.fillStyle = C.card; ctx.fill(); ctx.lineWidth = 4; ctx.strokeStyle = col; ctx.stroke();
    ctx.fillStyle = col; ctx.fillRect(x + 30, y + 30, 50, 8);
    text(ctx, n, x + 30, y + 86, fU(34, 800), '#fff');
    text(ctx, pr, x + 30, y + 178, fU(88, 800), '#fff'); ctx.font = fU(88, 800);
    text(ctx, 'zł / mies.', x + 40 + ctx.measureText(pr).width, y + 178, fU(26, 600), C.mute);
    L.forEach((s, j) => text(ctx, '✓  ' + s, x + 30, y + 260 + j * 62, fU(25, 600), j === 2 && i ? '#fff' : '#ddd'));
  });
  const p = ein(t, 12, 12.5);
  if (p > 0) { ctx.globalAlpha = p; text(ctx, 'Ceny netto · umowa z miesiąca na miesiąc · budżet na reklamy osobno', 620, 900, fU(28, 600), C.mute); ctx.globalAlpha = 1; }
};
S.cta = (ctx, t, d, IMG) => {
  bg(ctx, t);
  rise(ctx, 'Zacznijmy od próby.', 120, 260, fD(130), C.ink, t, 0.2, { step: 0.1 });
  const p1 = ein(t, 1.6, 2.1);
  ctx.globalAlpha = p1; para(ctx, 'Zdjęcia 2–3 dań i krótka rolka za 89 zł – odliczamy je potem od sesji.', 125, 360, fU(46, 600), '#fff', 980, 60); ctx.globalAlpha = 1;
  const k = sp(t, 4.0);
  if (k > 0) {
    const x = 125, y = lerp(H, 520, k);
    rrect(ctx, x, y, 760, 170, 40); ctx.fillStyle = C.mag; ctx.fill();
    text(ctx, 'Napisz SMS – przyjadę', x + 40, y + 62, fU(32, 700), '#fff');
    text(ctx, '609 040 274', x + 40, y + 140, fU(76, 800), '#fff');
  }
  const q = sp(t, 5.2);
  if (q > 0 && IMG.qrsms) { const s = 300 * Math.min(1, q); rrect(ctx, 1080 - 14, 470 - 14, 328, 328, 24); ctx.globalAlpha = Math.min(1, q); ctx.fillStyle = '#fff'; ctx.fill(); ctx.drawImage(IMG.qrsms, 1080 + (300 - s) / 2, 470 + (300 - s) / 2, s, s); text(ctx, 'zeskanuj – SMS gotowy', 1094 + 150, 850, fU(26, 600), C.mute, 'center'); ctx.globalAlpha = 1; }
  const l = ein(t, 7, 7.6);
  logo(ctx, IMG, 1480, 500, 330, l);
  ctx.globalAlpha = l; text(ctx, 'aiprints.pl', 1480, 640, fU(34, 700), '#fff'); text(ctx, 'Chorzów · Bytom · Katowice', 1480, 690, fU(24, 600), C.mute); ctx.globalAlpha = 1;
};

// ------------------------------------------------------------------ SCENY 9:16 (film do klienta)
const V = {};
const PX = 80;
V.hello = (ctx, t, d, IMG) => {
  bg(ctx, t);
  logo(ctx, IMG, PX, 270, 360, ein(t, 0.1, 0.6));
  rise(ctx, 'Dzień dobry,', PX, 560, fD(130), C.ink, t, 0.3);
  rise(ctx, 'tu Artur.', PX, 700, fD(130), C.ink, t, 0.9);
  rise(ctx, 'Robię zdjęcia i rolki', PX, 860, fU(64, 800), '#fff', t, 2.6, { step: 0.07 });
  rise(ctx, 'dla lokali.', PX, 940, fU(64, 800), C.mag, t, 3.0, { step: 0.07 });
  ['food1', 'coffee', 'salon'].forEach((key, i) => { const k = sp(t, 3.8 + i * 0.25); if (k <= 0) return;
    const w = 290, x = PX + i * (w + 25), y = lerp(H, 1120, k);
    ctx.save(); ctx.globalAlpha = Math.min(1, k); rrect(ctx, x, y, w, w + 60, 20); ctx.fillStyle = '#fff'; ctx.fill();
    photo(ctx, IMG, key, x + 10, y + 10, w - 20, w - 20, { radius: 14 }); ctx.fillStyle = [C.mag, C.cyan, C.yel][i]; ctx.fillRect(x + 10, y + w - 50, w - 20, 40);
    text(ctx, ['Nowe danie', 'Menu dnia', 'Nowa fryzura'][i], x + 22, y + w - 22, fU(24, 800), i === 2 ? '#111' : '#fff');
    text(ctx, '♥ ' + [118, 96, 132][i], x + 18, y + w + 40, fU(22, 700), '#111'); ctx.restore(); });
  tag(ctx, PX, 1500 - 40, ein(t, 4.6, 5));
  text(ctx, 'Chorzów · Bytom · Katowice', PX, 1030, fU(36, 600), C.mute);
};
V.sprzet = (ctx, t, d, IMG) => {
  bg(ctx, t);
  rise(ctx, 'Przyjeżdżam do Was', PX, 380, fD(104), C.ink, t, 0.1, { step: 0.08 });
  const tiles = [['camera', 'Zdjęcia', C.mag], ['gimbal', 'Wideo', C.cyan], ['mic', 'Dźwięk', C.yel], ['drone', 'Dron', '#fff']];
  tiles.forEach(([ic, h, col], i) => {
    const k = sp(t, 0.6 + i * 0.6); if (k <= 0) return;
    const w = 440, x = PX + (i % 2) * (w + 40), y = lerp(H, 460 + Math.floor(i / 2) * 450, k);
    rrect(ctx, x, y, w, 420, 30); ctx.fillStyle = C.card; ctx.fill();
    glow(ctx, x + w / 2, y + 200, 200, col === '#fff' ? C.mag : col, 0.22);
    icon(ctx, ic, x + w / 2, y + 180, 180, t, col); text(ctx, h, x + w / 2, y + 370, fU(48, 800), '#fff', 'center');
  });
};
V.plan = (ctx, t, d, IMG) => {
  bg(ctx, t);
  rise(ctx, 'Rolki, posty', PX, 360, fD(110), C.ink, t, 0.1);
  rise(ctx, 'i plan na miesiąc.', PX, 480, fD(110), C.ink, t, 0.5);
  SLOTS.phone.rolki.forEach((r, i) => {
    const k = sp(t, 0.8 + i * 0.25);
    phone(ctx, r.x - 10, lerp(H + 60, r.y, k) - 10, r.w + 20, r.h + 20, (c, sx, sy, sw, sh) => { const im = IMG['poster-' + r.v]; if (im) cover(c, im, sx, sy, sw, sh); });
  });
  const nk = sp(t, 4.0);
  if (nk > 0) {
    const x = PX, y = lerp(H, 1160, nk), w = W - 2 * PX;
    ctx.save(); ctx.shadowColor = 'rgba(0,0,0,.5)'; ctx.shadowBlur = 40; rrect(ctx, x, y, w, 230, 30); ctx.fillStyle = '#fff'; ctx.fill(); ctx.restore();
    text(ctx, 'Plan na styczeń gotowy', x + 36, y + 70, fU(42, 800), '#111');
    text(ctx, '12 postów · 8 rolek', x + 36, y + 120, fU(32, 500), '#555');
    const acc = ein(t, 6.0, 6.4);
    rrect(ctx, x + 36, y + 142, 340, 66, 18); ctx.fillStyle = mix(C.mag, C.green, acc); ctx.fill();
    text(ctx, acc > 0.5 ? '✓ Zaakceptowano' : 'Akceptuję', x + 206, y + 186, fU(30, 800), '#fff', 'center');
  }
};
V.google = (ctx, t, d, IMG) => {
  bg(ctx, t);
  rise(ctx, 'Wizytówka', PX, 380, fD(120), C.ink, t, 0.1);
  rise(ctx, 'w mapach.', PX, 510, fD(120), C.ink, t, 0.4);
  const up = ein(t, 2.4, 3.3, E.inOutCubic), w = W - 2 * PX;
  const rows = [{ name: 'Bistro przy rynku', rating: 4.3, n: 41, good: false, y: [620, 1000] }, { name: 'Twój lokal', rating: 4.9, n: 126, good: true, y: [1000, 620] }];
  rows.forEach((r, i) => { const k = sp(t, 0.8 + i * 0.3); if (k > 0) placeCard(ctx, IMG, PX, lerp(r.y[0], r.y[1], up) + (1 - Math.min(1, k)) * 200, w, { ...r, a: Math.min(1, k), hi: r.good ? up : 0 }); });
  tag(ctx, PX + 20, 640, ein(t, 3.3, 3.6));
};
V.ceny = (ctx, t, d, IMG) => {
  bg(ctx, t);
  rise(ctx, 'Ile to kosztuje?', PX, 380, fD(112), C.ink, t, 0.1);
  const rows = [['Abonament', 'od 890 zł', 'netto / miesiąc', C.mag, 0.8], ['Jedna sesja', 'od 690 zł', 'netto', C.cyan, 3.4]];
  rows.forEach(([a, b, c2, col, s0], i) => { const k = sp(t, s0); if (k <= 0) return; const y = lerp(H, 480 + i * 380, k);
    rrect(ctx, PX, y, W - 2 * PX, 330, 34); ctx.fillStyle = C.card; ctx.fill(); ctx.strokeStyle = col; ctx.lineWidth = 5; ctx.stroke();
    text(ctx, a, PX + 44, y + 80, fU(44, 700), '#fff'); text(ctx, b, PX + 44, y + 210, fU(120, 800), '#fff'); text(ctx, c2, PX + 48, y + 280, fU(34, 600), C.mute); });
  const p = ein(t, 5.5, 6); ctx.globalAlpha = p; text(ctx, 'umowa z miesiąca na miesiąc', PX, 1300, fU(36, 600), C.mute); ctx.globalAlpha = 1;
};
V.cta = (ctx, t, d, IMG) => {
  bg(ctx, t);
  rise(ctx, 'Na początek', PX, 400, fD(118), C.ink, t, 0.1);
  rise(ctx, 'próbka za 89 zł:', PX, 530, fD(118), C.mag, t, 0.5);
  const p1 = ein(t, 1.4, 1.9); ctx.globalAlpha = p1; para(ctx, 'zdjęcia 2–3 dań i krótka rolka. Kwotę odliczamy od sesji.', PX, 640, fU(52, 700), '#fff', W - 2 * PX, 66); ctx.globalAlpha = 1;
  const k = sp(t, 3.2);
  if (k > 0) { const y = lerp(H, 830, k); rrect(ctx, PX, y, W - 2 * PX, 200, 40); ctx.fillStyle = C.mag; ctx.fill();
    text(ctx, 'Napisz SMS – przyjadę', PX + 44, y + 70, fU(38, 700), '#fff'); text(ctx, '609 040 274', PX + 44, y + 160, fU(86, 800), '#fff'); }
  const q = sp(t, 4.4);
  if (q > 0 && IMG.qrsms) { ctx.globalAlpha = Math.min(1, q); rrect(ctx, PX, 1080, 300, 300, 24); ctx.fillStyle = '#fff'; ctx.fill(); ctx.drawImage(IMG.qrsms, PX + 10, 1090, 280, 280); ctx.globalAlpha = 1; }
  const l = ein(t, 5.5, 6); logo(ctx, IMG, PX + 360, 1120, 360, l); ctx.globalAlpha = l; text(ctx, 'aiprints.pl', PX + 360, 1280, fU(40, 700), '#fff'); ctx.globalAlpha = 1;
};

// ------------------------------------------------------------------ montaż
const FN = P ? V : S;
function scene(ctx, s, t, IMG) { FN[s.id](ctx, t - s.t0, s.d, IMG); }
const HITS = []; // wypełniane w init: przejścia scen (sekundy → beaty)

M.film({
  fonts: [fD(100), fU(40, 600), fU(40, 800)],
  samples: (t) => 4,
  images: {
    logo: 'assets/img/logo-white.svg', qrsms: 'assets/img/qr-sms.png', qr: 'assets/img/qr.png',
    cafe: 'assets/img/folia-owv-witryna-1.jpg', coffee: 'assets/img/stojak-akryl-nadruk-1.jpg', rollup: 'assets/img/rollup-salon-1.jpg',
    cennik: 'assets/img/cennik-salon-1.jpg', stojak: 'assets/img/stojak-akryl-nadruk-1.jpg', qrsoc: 'assets/img/naklejki-qr-social-1.jpg', witryna: 'assets/img/folia-owv-witryna-1.jpg',
    uv: 'assets/img/p-uv.jpg', ltkosz: 'assets/img/lt-koszulka.jpg', ltkomplet: 'assets/img/lt-komplet.jpg', ltpot: 'assets/img/lt-potykacz.jpg', ltmenu: 'assets/img/lt-menu.jpg',
    'poster-r1': 'assets/img/poster-r1.jpg', 'poster-r2': 'assets/img/poster-r2.jpg', 'poster-r3': 'assets/img/poster-r3.jpg', 'poster-druk': 'assets/img/poster-druk.jpg',
    // zdjęcia przykładowe (AI, Magnific) – gdy dotrą; do tego czasu FALL
    food1: 'assets/img/ai-food1.jpg', food2: 'assets/img/ai-food2.jpg', food3: 'assets/img/ai-food3.jpg', food4: 'assets/img/ai-food4.jpg',
    salon: 'assets/img/ai-salon.jpg', interior: 'assets/img/ai-interior.jpg',
  },
  hits: HITS,
  init() { SC.forEach((s, i) => { if (i) HITS.push([M.U(s.t0), s.id, 'whoosh', { len: 0.45, gain: 0.5 }]); }); HITS.push([M.U(SC[SC.length - 1].t0 + 4), 'sms', 'pop', { pitch: 'E6' }]); },
  draw(ctx, u, t, IMG) {
    let i = SC.findIndex((s) => t < s.t0 + s.d); if (i < 0) i = SC.length - 1;
    const cur = SC[i], lt = t - cur.t0, TR = 0.6;
    if (i > 0 && lt < TR) {
      const k = E.inOutCubic(lt / TR), dy = P ? H : W;
      ctx.save(); if (P) ctx.translate(0, -k * dy); else ctx.translate(-k * dy, 0); scene(ctx, SC[i - 1], t, IMG); ctx.restore();
      ctx.save(); if (P) ctx.translate(0, (1 - k) * dy); else ctx.translate((1 - k) * dy, 0); scene(ctx, cur, t, IMG); ctx.restore();
    } else scene(ctx, cur, t, IMG);
    subtitles(ctx, t);
    // pasek postępu marki (C/M/Y) na dole
    const tot = SC[SC.length - 1].t0 + SC[SC.length - 1].d, pw = W * clamp(t / tot);
    ctx.fillStyle = C.cyan; ctx.fillRect(0, H - 6, pw / 3, 6); ctx.fillStyle = C.mag; ctx.fillRect(pw / 3, H - 6, pw / 3, 6); ctx.fillStyle = C.yel; ctx.fillRect(2 * pw / 3, H - 6, pw / 3, 6);
  },
});
