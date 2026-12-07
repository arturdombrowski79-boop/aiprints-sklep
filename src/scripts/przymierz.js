// Silnik podglądu: zdjęcie klienta nakładane na sceny produktów w <canvas>. Nic nie jest wysyłane na serwer.
const cache = new Map();
export const loadImg = (src) => {
  if (!cache.has(src)) cache.set(src, new Promise((ok, no) => { const i = new Image(); i.decoding = 'async'; i.onload = () => ok(i); i.onerror = no; i.src = src; }));
  return cache.get(src);
};
const layer = (w, h) => { const c = document.createElement('canvas'); c.width = w; c.height = h; return c; };

// zdjęcie „cover” w polu w×h; view = { z: przybliżenie ≥1, x, y: przesunięcie −1..1 }
function cover(ctx, img, x, y, w, h, view = {}) {
  const z = view.z || 1; const s = Math.max(w / img.width, h / img.height) * z;
  const dw = img.width * s, dh = img.height * s;
  const ox = (dw - w) / 2 * (1 + (view.x || 0) * -1), oy = (dh - h) / 2 * (1 + (view.y || 0) * -1);
  ctx.drawImage(img, x - Math.max(0, Math.min(dw - w, ox)), y - Math.max(0, Math.min(dh - h, oy)), dw, dh);
}
const rr = (ctx, x, y, w, h, r) => { ctx.beginPath(); ctx.roundRect ? ctx.roundRect(x, y, w, h, r) : ctx.rect(x, y, w, h); };

// obraz → czworokąt (ujęcie pod kątem): siatka trójkątów, każdy przekształcony afinicznie (interpolacja dwuliniowa rogów)
function warp(ctx, src, q, N = 14) {
  const P = (u, v) => [(1 - u) * (1 - v) * q[0][0] + u * (1 - v) * q[1][0] + u * v * q[2][0] + (1 - u) * v * q[3][0], (1 - u) * (1 - v) * q[0][1] + u * (1 - v) * q[1][1] + u * v * q[2][1] + (1 - u) * v * q[3][1]];
  const W = src.width, H = src.height;
  const tri = (s0, s1, s2, d0, d1, d2) => {
    ctx.save(); const c = [(d0[0] + d1[0] + d2[0]) / 3, (d0[1] + d1[1] + d2[1]) / 3]; const g = (p) => [p[0] + (p[0] - c[0]) * 0.02 + Math.sign(p[0] - c[0]) * 0.4, p[1] + (p[1] - c[1]) * 0.02 + Math.sign(p[1] - c[1]) * 0.4];
    const e0 = g(d0), e1 = g(d1), e2 = g(d2); ctx.beginPath(); ctx.moveTo(e0[0], e0[1]); ctx.lineTo(e1[0], e1[1]); ctx.lineTo(e2[0], e2[1]); ctx.closePath(); ctx.clip();
    const den = s0[0] * (s1[1] - s2[1]) + s1[0] * (s2[1] - s0[1]) + s2[0] * (s0[1] - s1[1]);
    const a = (d0[0] * (s1[1] - s2[1]) + d1[0] * (s2[1] - s0[1]) + d2[0] * (s0[1] - s1[1])) / den, b = (d0[1] * (s1[1] - s2[1]) + d1[1] * (s2[1] - s0[1]) + d2[1] * (s0[1] - s1[1])) / den;
    const cc = (d0[0] * (s2[0] - s1[0]) + d1[0] * (s0[0] - s2[0]) + d2[0] * (s1[0] - s0[0])) / den, d = (d0[1] * (s2[0] - s1[0]) + d1[1] * (s0[0] - s2[0]) + d2[1] * (s1[0] - s0[0])) / den;
    const e = (d0[0] * (s1[0] * s2[1] - s2[0] * s1[1]) + d1[0] * (s2[0] * s0[1] - s0[0] * s2[1]) + d2[0] * (s0[0] * s1[1] - s1[0] * s0[1])) / den, f = (d0[1] * (s1[0] * s2[1] - s2[0] * s1[1]) + d1[1] * (s2[0] * s0[1] - s0[0] * s2[1]) + d2[1] * (s0[0] * s1[1] - s1[0] * s0[1])) / den;
    ctx.setTransform(a, b, cc, d, e, f); ctx.drawImage(src, 0, 0); ctx.restore();
  };
  for (let i = 0; i < N; i++) for (let j = 0; j < N; j++) {
    const u0 = i / N, u1 = (i + 1) / N, v0 = j / N, v1 = (j + 1) / N;
    const s00 = [u0 * W, v0 * H], s10 = [u1 * W, v0 * H], s11 = [u1 * W, v1 * H], s01 = [u0 * W, v1 * H];
    tri(s00, s10, s11, P(u0, v0), P(u1, v0), P(u1, v1)); tri(s00, s11, s01, P(u0, v0), P(u1, v1), P(u0, v1));
  }
}

// grawer 3D w szkle: jasność zdjęcia → gęstość białych punktów, brzegi wygaszone
function engrave(img, w, h, view) {
  const c = layer(w, h), x = c.getContext('2d', { willReadFrequently: true });
  x.filter = 'grayscale(1) contrast(1.35) brightness(1.08)'; cover(x, img, 0, 0, w, h, view); x.filter = 'none';
  const d = x.getImageData(0, 0, w, h), p = d.data;
  for (let i = 0, n = 0; i < p.length; i += 4, n++) {
    const px = n % w, py = (n / w) | 0;
    const e = Math.min(1, Math.min(px, w - px, py, h - py) / (Math.min(w, h) * 0.09)); // miękkie brzegi
    const l = p[i] / 255, grain = 0.78 + Math.random() * 0.44;
    const a = Math.max(0, (Math.pow(l, 1.7) - 0.04)) * e * grain;
    p[i] = 250; p[i + 1] = 252; p[i + 2] = 255; p[i + 3] = Math.min(255, a * 235);
  }
  x.putImageData(d, 0, 0); return c;
}

export async function render(cv, sc, photo, view = {}, opt = {}) {
  const base = await loadImg(sc.img);
  const [shade, front, mask, hi, disp] = await Promise.all([sc.shade && loadImg(sc.shade), sc.front && loadImg(sc.front), sc.mask && loadImg(sc.mask), sc.hi && loadImg(sc.hi), sc.disp && loadImg(sc.disp)]);
  cv.width = sc.w; cv.height = sc.h; const ctx = cv.getContext('2d');
  ctx.drawImage(base, 0, 0, sc.w, sc.h);
  if (photo) {
    const [x1, y1, x2, y2] = sc.box, w = x2 - x1, h = y2 - y1;
    if (sc.fx === 'engrave') {
      const e = engrave(photo, w, h, view);
      ctx.save(); ctx.globalCompositeOperation = 'screen'; ctx.globalAlpha = 0.35; ctx.filter = 'blur(6px)'; ctx.drawImage(e, x1, y1); ctx.restore(); // poświata
      ctx.drawImage(e, x1, y1);
    } else if (sc.fx === 'sticker') {
      // naklejka: proporcje zdjęcia, ~52% szerokości klapy, lekko obrócona, biały margines i cień
      const ar = photo.width / photo.height; let sw = w * 0.52, sh = sw / ar; if (sh > h * 0.7) { sh = h * 0.7; sw = sh * ar; }
      const m = Math.max(10, sw * 0.045), cx = x1 + w * 0.5, cy = y1 + h * 0.5;
      ctx.save(); ctx.translate(cx, cy); ctx.rotate(-0.07);
      ctx.shadowColor = 'rgba(0,0,0,.28)'; ctx.shadowBlur = 14; ctx.shadowOffsetY = 5;
      rr(ctx, -sw / 2 - m, -sh / 2 - m, sw + 2 * m, sh + 2 * m, m * 1.6); ctx.fillStyle = '#fbfbfa'; ctx.fill();
      ctx.shadowColor = 'transparent'; ctx.save(); rr(ctx, -sw / 2, -sh / 2, sw, sh, m * 0.8); ctx.clip(); cover(ctx, photo, -sw / 2, -sh / 2, sw, sh, view); ctx.restore();
      const g = ctx.createLinearGradient(-sw / 2, -sh / 2, sw / 2, sh / 2); g.addColorStop(0, 'rgba(255,255,255,.22)'); g.addColorStop(0.45, 'rgba(255,255,255,0)'); g.addColorStop(1, 'rgba(255,255,255,.08)');
      rr(ctx, -sw / 2 - m, -sh / 2 - m, sw + 2 * m, sh + 2 * m, m * 1.6); ctx.fillStyle = g; ctx.fill(); ctx.restore();
    } else {
      const L = layer(sc.w, sc.h), x = L.getContext('2d');
      x.save(); x.beginPath(); if (sc.quad) { sc.quad.forEach(([a, b], k) => k ? x.lineTo(a, b) : x.moveTo(a, b)); x.closePath(); } else x.rect(x1, y1, w, h); x.clip();
      if (sc.quad) { const f = layer(Math.round(w), Math.round(h)); cover(f.getContext('2d'), photo, 0, 0, f.width, f.height, view); warp(x, f, sc.quad); }
      else if (disp) { const f = layer(Math.round(w), Math.round(h)); cover(f.getContext('2d'), photo, 0, 0, f.width, f.height, view); x.drawImage(displace(f, disp, x1, y1, sc.dk || 6), x1, y1); }
      else cover(x, photo, x1, y1, w, h, view);
      if (shade) { x.globalCompositeOperation = 'multiply'; x.drawImage(shade, 0, 0, sc.w, sc.h); }
      if (hi) { x.globalCompositeOperation = 'screen'; x.globalAlpha = 0.55; x.drawImage(hi, 0, 0, sc.w, sc.h); x.globalAlpha = 1; }
      x.restore();
      if (mask) { x.globalCompositeOperation = 'destination-in'; x.drawImage(mask, 0, 0, sc.w, sc.h); }
      ctx.drawImage(L, 0, 0);
    }
  }
  if (front) ctx.drawImage(front, 0, 0, sc.w, sc.h);
  if (opt.mark) { // znak wodny przy pobieraniu
    const s = Math.round(sc.w / 46); ctx.font = `600 ${s}px system-ui, sans-serif`; ctx.textAlign = 'right';
    ctx.fillStyle = 'rgba(0,0,0,.35)'; ctx.fillText('Podgląd · AiPrints.pl', sc.w - s * 0.9 + 1, sc.h - s * 0.9 + 1);
    ctx.fillStyle = 'rgba(255,255,255,.9)'; ctx.fillText('Podgląd · AiPrints.pl', sc.w - s * 0.9, sc.h - s * 0.9);
  }
}

// wygięcie zdjęcia na fałdach: przesunięcie pikseli wg spadku mapy wysokości (disp, skala szarości)
function displace(src, dimg, x1, y1, k) {
  const w = src.width, h = src.height, D = layer(w, h), dx = D.getContext('2d');
  dx.drawImage(dimg, -x1, -y1); const dm = dx.getImageData(0, 0, w, h).data;
  const s = src.getContext('2d').getImageData(0, 0, w, h), sd = s.data, o = dx.createImageData(w, h), od = o.data;
  const L = (x, y) => dm[(Math.min(h - 1, Math.max(0, y)) * w + Math.min(w - 1, Math.max(0, x))) * 4];
  for (let y = 0; y < h; y++) for (let x = 0; x < w; x++) {
    const gx = (L(x + 2, y) - L(x - 2, y)) / 4, gy = (L(x, y + 2) - L(x, y - 2)) / 4;
    const fx = Math.min(w - 1.001, Math.max(0, x - gx * k)), fy = Math.min(h - 1.001, Math.max(0, y - gy * k));
    const x0 = fx | 0, y0 = fy | 0, ax = fx - x0, ay = fy - y0, i = (y * w + x) * 4;
    const a = (y0 * w + x0) * 4, b = a + 4, c = a + w * 4, d = c + 4;
    for (let ch = 0; ch < 4; ch++) od[i + ch] = (sd[a + ch] * (1 - ax) + sd[b + ch] * ax) * (1 - ay) + (sd[c + ch] * (1 - ax) + sd[d + ch] * ax) * ay;
  }
  dx.putImageData(o, 0, 0); return D;
}

// wczytanie zdjęcia z dysku/telefonu, zmniejszone do 2400 px (szybciej, mniej pamięci)
export async function readPhoto(file) {
  const url = URL.createObjectURL(file);
  try {
    const i = await loadImgFresh(url); const k = Math.min(1, 2400 / Math.max(i.width, i.height));
    if (k === 1) return i;
    const c = layer(Math.round(i.width * k), Math.round(i.height * k)); c.getContext('2d').drawImage(i, 0, 0, c.width, c.height); return c;
  } finally { setTimeout(() => URL.revokeObjectURL(url), 5000); }
}
const loadImgFresh = (src) => new Promise((ok, no) => { const i = new Image(); i.onload = () => ok(i); i.onerror = () => no(new Error('Nie udało się otworzyć zdjęcia – wybierz plik JPG lub PNG.')); i.src = src; });
