#!/usr/bin/env python3
"""Audyt SEO on-page zbudowanej strony (prod/*.html) – do uruchamiania co tydzień po `bash tools/build.sh`.

  python3 tools/seo_audit.py            # krótkie podsumowanie
  python3 tools/seo_audit.py -v         # + szczegóły (do 15 przykładów na problem)
  python3 tools/seo_audit.py -v --all   # + wszystkie przykłady
  python3 tools/seo_audit.py --json out.json   # liczby i listy do porównań przed/po

Sprawdza: <title> (długość, duplikaty), meta description (brak, duplikat, <70 / >160 znaków), liczba H1,
alt zdjęć (brak / bezużyteczny), canonical, og:title/og:image, JSON-LD (błędy parsowania, brakujące pola
Product/Offer/BreadcrumbList), strony indeksowane z <150 słowami widocznego tekstu, linki wewnętrzne do
nieistniejących stron.
"""
import glob, json, os, re, sys
from collections import defaultdict, Counter
from bs4 import BeautifulSoup

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'prod')
SITE = 'https://aiprints.pl/'
SKIP_LINK_PREFIX = ('api/', 'feed/', 'cdn-cgi/')
USELESS_ALT = re.compile(r'^(img|image|obraz|zdjęcie|zdjecie|foto|photo|picture|grafika|\d+|[\w-]+\.(jpe?g|png|webp|svg))$', re.I)
TITLE_MIN, TITLE_MAX = 30, 65
DESC_MIN, DESC_MAX = 70, 160
THIN = 150


def redirects():
    """Adresy, które .htaccess przekierowuje 301 (link do nich działa, ale to zbędny skok)."""
    pats = []
    f = os.path.join(ROOT, '.htaccess')
    if os.path.exists(f):
        for line in open(f, encoding='utf-8', errors='ignore'):
            m = re.match(r'\s*RewriteRule\s+(\^\S+)\s+\S+\s+\[[^\]]*R=301', line)
            if m and m.group(1) != '^':
                try: pats.append(re.compile(m.group(1)))
                except re.error: pass
    return pats


def visible_words(soup):
    s = BeautifulSoup(str(soup.body or soup), 'lxml')
    for t in s(['script', 'style', 'noscript', 'template', 'svg', 'header', 'footer', 'nav', 'form', 'button']):
        t.decompose()
    # koszyk/kasa w layoucie (CartCheckout) to nie treść strony
    for t in s.select('[id^=cart], [id^=checkout], #ck, dialog, aside'):
        t.decompose()
    main = s.find('main') or s
    return len(re.findall(r'\w+', main.get_text(' '), re.U))


def ld_items(data):
    out = []
    def walk(x):
        if isinstance(x, list):
            for y in x: walk(y)
        elif isinstance(x, dict):
            if '@graph' in x: walk(x['@graph'])
            if '@type' in x: out.append(x)
    walk(data)
    return out


def audit():
    files = sorted(glob.glob(os.path.join(ROOT, '*.html')))
    names = {os.path.basename(f)[:-5] for f in files}
    reds = redirects()
    P = defaultdict(list)  # problem -> [(page, detail)]
    titles, descs = defaultdict(list), defaultdict(list)
    stats = Counter()
    for f in files:
        n = os.path.basename(f)[:-5]
        if n.startswith('google'): continue  # plik weryfikacji Search Console
        url = '' if n == 'index' else n
        html = open(f, encoding='utf-8').read()
        soup = BeautifulSoup(html, 'lxml')
        robots = soup.find('meta', attrs={'name': 'robots'})
        noindex = bool(robots and 'noindex' in robots.get('content', '')) or n in ('404', 'admin')
        stats['pages'] += 1
        if noindex:
            stats['noindex'] += 1
        # --- title
        t = (soup.title.string or '').strip() if soup.title else ''
        if noindex:
            # strony techniczne (admin, konto, 404…): sprawdzamy tylko JSON-LD i linki
            t = ''
        elif not t: P['title: brak'].append((n, ''))
        else:
            if not noindex: titles[t].append(n)
            if len(t) > TITLE_MAX: P[f'title: za długi (>{TITLE_MAX})'].append((n, f'{len(t)}: {t}'))
            if len(t) < TITLE_MIN: P[f'title: za krótki (<{TITLE_MIN})'].append((n, f'{len(t)}: {t}'))
            if t.endswith('…'): P['title: ucięty (…)'].append((n, t))
            if re.search(r'\d\.\d+ zł', t): P['title: cena z kropką zamiast przecinka'].append((n, t))
            if re.search(r'zł \([^)]*\d\+', t): P['title: progi cenowe w tytule'].append((n, t))
            if not noindex and n != 'index' and 'AiPrints' not in t and len(t) + 14 <= 62: P['title: bez marki, choć się mieści'].append((n, t))
        # --- description
        md = soup.find('meta', attrs={'name': 'description'})
        dsc = (md.get('content') or '').strip() if md else ''
        if noindex: pass
        elif not dsc: P['description: brak'].append((n, ''))
        else:
            if not noindex: descs[dsc].append(n)
            if len(dsc) > DESC_MAX: P[f'description: za długi (>{DESC_MAX})'].append((n, f'{len(dsc)}'))
            if len(dsc) < DESC_MIN: P[f'description: za krótki (<{DESC_MIN})'].append((n, f'{len(dsc)}: {dsc}'))
        # --- H1
        h1 = soup.find_all('h1')
        if len(h1) != 1 and not noindex: P['h1: liczba ≠ 1'].append((n, str(len(h1))))
        # --- alt
        for im in soup.find_all('img'):
            stats['img'] += 1
            a = im.get('alt')
            src = im.get('src', '')
            decorative = im.get('aria-hidden') == 'true' or im.get('role') == 'presentation' or \
                any(a.get('aria-hidden') == 'true' for a in im.parents if hasattr(a, 'get'))
            if a is None:
                P['img: brak atrybutu alt'].append((n, src))
            elif a.strip() == '' and not decorative:
                # pusty alt = dekoracja; liczymy osobno, żeby widzieć zdjęcia produktów bez opisu
                stats['img_alt_empty'] += 1
                if '/hf/' in src or '/realizacje/' in src or '/hero/' in src:
                    P['img: pusty alt przy zdjęciu produktu/realizacji'].append((n, src))
            elif a and USELESS_ALT.match(a.strip()):
                P['img: bezużyteczny alt'].append((n, f'{a} ({src})'))
        # --- canonical
        can = soup.find('link', rel='canonical')
        ch = can.get('href', '') if can else ''
        if noindex: pass
        elif not ch: P['canonical: brak'].append((n, ''))
        elif not noindex and ch != SITE + url:
            P['canonical: inny niż adres strony'].append((n, ch))
        # --- open graph
        if noindex: pass
        elif not soup.find('meta', property='og:title'): P['og:title brak'].append((n, ''))
        ogi = soup.find('meta', property='og:image')
        if noindex: pass
        elif not ogi or not ogi.get('content', '').startswith('http'): P['og:image brak/względny'].append((n, ogi.get('content', '') if ogi else ''))
        # --- JSON-LD
        types = set()
        for sc in soup.find_all('script', type='application/ld+json'):
            try:
                data = json.loads(sc.string or '')
            except Exception as e:
                P['json-ld: błąd parsowania'].append((n, str(e)[:80])); continue
            for it in ld_items(data):
                ty = it.get('@type'); ty = ty if isinstance(ty, str) else ','.join(ty)
                types.add(ty)
                if ty == 'Product':
                    for k in ('name', 'image', 'description', 'offers', 'brand'):
                        if not it.get(k): P[f'json-ld Product: brak {k}'].append((n, ''))
                    of = it.get('offers') or {}
                    of = of[0] if isinstance(of, list) and of else of
                    if isinstance(of, dict) and of:
                        for k in ('price', 'priceCurrency', 'availability', 'url'):
                            if not of.get(k) and not (k == 'price' and of.get('lowPrice')): P[f'json-ld Offer: brak {k}'].append((n, ''))
                        u = of.get('url', '')
                        if u and u.endswith('.html'): P['json-ld Offer: url z .html'].append((n, u))
                    if isinstance(it.get('image'), str) and it['image'].endswith('.svg'):
                        P['json-ld Product: obraz SVG (placeholder)'].append((n, it['image']))
                if ty == 'BreadcrumbList':
                    for li in it.get('itemListElement', []):
                        if not li.get('item') or not li.get('name'): P['json-ld Breadcrumb: niepełny element'].append((n, str(li)[:60]))
                        elif li['item'].endswith('.html'): P['json-ld Breadcrumb: url z .html'].append((n, li['item'])); break
        stats['ld_' + ('product' if 'Product' in types else 'none')] += 0
        if 'Product' in types: stats['ld_product'] += 1
        if 'BreadcrumbList' in types: stats['ld_breadcrumb'] += 1
        is_prod = bool(soup.select_one('#cfg, #quote')) and 'Okruszki' in html
        is_cat = soup.select_one('[aria-label=Okruszki]') is not None and not is_prod
        if (is_prod or is_cat) and 'BreadcrumbList' not in types and not noindex:
            P['json-ld: brak BreadcrumbList (produkt/kategoria)'].append((n, ''))
        # --- cienka treść
        if not noindex:
            w = visible_words(soup)
            if w < THIN: P[f'treść: < {THIN} słów'].append((n, str(w)))
        # --- linki wewnętrzne
        for a in soup.find_all('a', href=True):
            h = a['href'].strip()
            if h.startswith(SITE): h = '/' + h[len(SITE):]
            if not h.startswith('/') or h.startswith('//'): continue
            path = re.split(r'[?#]', h)[0].lstrip('/')
            if path == '' or path.startswith(SKIP_LINK_PREFIX): continue
            stats['links'] += 1
            if path.endswith('.html'): path2 = path[:-5]
            else: path2 = path.rstrip('/')
            if path2 in names: continue
            if os.path.exists(os.path.join(ROOT, path)): continue
            if any(r.match(path) for r in reds):
                P['link: do adresu z przekierowaniem 301'].append((n, '/' + path)); continue
            P['link: do nieistniejącej strony'].append((n, '/' + path))
    for t, ps in titles.items():
        if len(ps) > 1: P['title: duplikat'].append((', '.join(ps[:6]) + ('…' if len(ps) > 6 else ''), t))
    for t, ps in descs.items():
        if len(ps) > 1: P['description: duplikat'].append((', '.join(ps[:6]) + ('…' if len(ps) > 6 else ''), t[:80]))
    return P, stats


def main():
    if not os.path.isdir(ROOT):
        sys.exit('Brak prod/ – najpierw: bash tools/build.sh')
    P, st = audit()
    v = '-v' in sys.argv; allx = '--all' in sys.argv
    print(f"Audyt SEO: {st['pages']} stron ({st['noindex']} noindex), {st['img']} zdjęć, {st['links']} linków wewnętrznych, "
          f"Product JSON-LD: {st['ld_product']}, BreadcrumbList: {st['ld_breadcrumb']}")
    if not P: print('Brak problemów.')
    for k in sorted(P, key=lambda k: (-len(P[k]), k)):
        pages = {p for p, _ in P[k]}
        print(f'  {len(P[k]):5d}  {k}' + (f'  ({len(pages)} stron)' if len(pages) != len(P[k]) else ''))
        if v:
            for p, dtl in (P[k] if allx else P[k][:15]):
                print(f'         - {p}: {dtl}')
    if '--json' in sys.argv:
        out = sys.argv[sys.argv.index('--json') + 1]
        json.dump({'stats': st, 'counts': {k: len(x) for k, x in P.items()}, 'details': P}, open(out, 'w'), ensure_ascii=False, indent=1)


if __name__ == '__main__':
    main()
