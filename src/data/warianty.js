// Zdjęcie dla wybranego wariantu (8.12): po kliknięciu wariantu galeria przechodzi do jego zdjęcia.
// Źródła (w tej kolejności):
//  1) src/data/warianty-zdjecia.json – ręczne przypisanie istniejącego zdjęcia: { slug: { "Wariant": "img/hf/…jpg" } }
//  2) plik public/img/hf/<slug>-v-<nazwa-wariantu>.jpg (np. naszyjnik-grawer-v-serce.jpg) – dodawany sam,
//     tak zapisujemy nowe ujęcia z koparki (1200×900, potem python3 tools/webp.py).
// Wariant bez zdjęcia: galeria zostaje, pod nią podpis, który wariant widać na zdjęciach.
import fs from 'node:fs';

const PL = { ą: 'a', ć: 'c', ę: 'e', ł: 'l', ń: 'n', ó: 'o', ś: 's', ź: 'z', ż: 'z' };
export const vslug = (k) => k.toLowerCase().replace(/[ąćęłńóśźż]/g, (c) => PL[c]).normalize('NFD').replace(/[̀-ͯ]/g, '')
  .replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '').slice(0, 60);
export const vfile = (slug, k) => `img/hf/${slug}-v-${vslug(k)}.jpg`;
// ścieżki od katalogu repo (build i narzędzia uruchamiamy z katalogu głównego)
const MAP = JSON.parse(fs.readFileSync(process.cwd() + '/src/data/warianty-zdjecia.json', 'utf8'));
const has = (f) => fs.existsSync(process.cwd() + '/public/' + f);

// { k: img } dla wariantów, które mają zdjęcie, + `on` = wariant widoczny na zdjęciach domyślnych (z JSON, klucz "_on")
export function variantImgs(slug, keys) {
  const m = MAP[slug] || {}, out = {};
  for (const k of keys) {
    const f = m[k] || (has(vfile(slug, k)) ? vfile(slug, k) : null);
    if (f) out[k] = f;
  }
  return { imgs: out, on: m._on || null };
}
export { MAP };
