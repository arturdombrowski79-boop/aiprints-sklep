<?php
// AiPrints.pl – wspólne funkcje backendu (PHP 8, bez zależności). Klucze tylko w api/config.php na serwerze.
declare(strict_types=1);
error_reporting(E_ALL); ini_set('display_errors', '0'); date_default_timezone_set('Europe/Warsaw');

const API = __DIR__;
require_once API . '/terminy.php';
function cfg(string $k, $def = null) {
  static $c = null;
  if ($c === null) $c = is_file(API . '/config.php') ? require API . '/config.php' : [];
  return $c[$k] ?? $def;
}
// Kody rabatowe: 'codes' z config.php + api/data/codes.json (zmieniane z panelu albo workflow „Kody rabatowe”). Klucze WIELKIMI literami.
const CODES_FILE = API . '/data/codes.json';
// 10.12: produkty, które nie mieszczą się w czarne pudełko premium (max 235×235) – bez dopłaty za pudełko (ta sama lista co NOBOX w src/data/ship.js)
const NOBOX = ['deska-do-krojenia'];
function codes(): array {
  $c = [];
  foreach ([(array)cfg('codes', []), is_file(CODES_FILE) ? (array)json_decode((string)file_get_contents(CODES_FILE), true) : []] as $src)
    foreach ($src as $k => $v) { $k = strtoupper(trim((string)$k)); $v = (float)$v; if ($k !== '') $c[$k] = $v; }
  return array_filter($c, fn($v) => $v > 0 && $v < 100);
}
function codes_save(array $file): bool {
  ksort($file); return file_put_contents(CODES_FILE, json_encode($file, JSON_PRETTY_PRINT | JSON_UNESCAPED_UNICODE), LOCK_EX) !== false;
}
function out($data, int $code = 200): never {
  http_response_code($code); header('Content-Type: application/json; charset=utf-8'); header('Cache-Control: no-store');
  echo json_encode($data, JSON_UNESCAPED_UNICODE); exit;
}
function fail(string $msg, int $code = 400): never { out(['error' => $msg], $code); }

// ——— baza (SQLite w api/data, katalog zablokowany w .htaccess) ———
function db(): PDO {
  static $db = null; if ($db) return $db;
  if (!is_dir(API . '/data')) mkdir(API . '/data', 0750, true);
  $db = new PDO('sqlite:' . API . '/data/sklep.sqlite', null, null, [PDO::ATTR_ERRMODE => PDO::ERRMODE_EXCEPTION, PDO::ATTR_DEFAULT_FETCH_MODE => PDO::FETCH_ASSOC]);
  $db->exec('PRAGMA journal_mode=WAL');
  $db->exec('CREATE TABLE IF NOT EXISTS orders (no TEXT PRIMARY KEY, created TEXT, email TEXT, name TEXT, phone TEXT, status TEXT, total REAL, data TEXT, session TEXT, paid TEXT, token TEXT)');
  $db->exec('CREATE TABLE IF NOT EXISTS events (id TEXT PRIMARY KEY, created TEXT)');
  $db->exec('CREATE TABLE IF NOT EXISTS withdrawals (id INTEGER PRIMARY KEY AUTOINCREMENT, created TEXT, no TEXT, email TEXT, name TEXT, scope TEXT)');
  return $db;
}
function catalog(): array { static $c = null; return $c ??= json_decode((string)file_get_contents(API . '/catalog.json'), true); }
function r2(float $v): float { return round($v + 1e-9, 2); }
function zl(float $v): string { $s = number_format($v, 2, ',', ' '); return (str_ends_with($s, ',00') ? substr($s, 0, -3) : $s) . ' zł'; }

// Cena jednostkowa liczona tak samo jak w sklepie (strona produktu / kreator), z promocją ważną w dniu zakupu.
function unit_price(array $it): float {
  if (($it['slug'] ?? '') === 'druk-3d-z-pliku') { require_once __DIR__ . '/p3d-lib.php'; return p3d_unit_price($it); } // kalkulator druku 3D
  $p = catalog()['products'][$it['slug'] ?? ''] ?? null; if (!$p) throw new Exception('Produkt niedostępny: ' . ($it['title'] ?? ''));
  $k = ($p['until'] && date('Y-m-d') <= $p['until']) ? (float)$p['k'] : 1.0;
  $qty = max(1, (int)($it['qty'] ?? 1));
  if (!empty($it['sides']) && $p['cr']) { // projekt z kreatora: cena bazowa (z promocją) + dopłata za drugą stronę
    $b = (float)((($it['opt'] ?? null) !== null && isset($p['o'][$it['opt']])) ? $p['o'][$it['opt']] : $p['b']); // wariant (np. lampka LED owalna / A5)
    foreach ($p['q'] as $t) if ($qty >= $t['q']) $b = (float)$t['p']; // rabaty ilościowe także w kreatorze
    $u = r2($b * $k); $sides = array_values(array_intersect(array_keys($p['cr']), (array)$it['sides']));
    if (count($sides) > 1) foreach ($sides as $s) $u += (float)$p['cr'][$s];
    return r2($u);
  }
  $u = (float)(($it['opt'] ?? null) !== null && isset($p['o'][$it['opt']]) ? $p['o'][$it['opt']] : $p['b']);
  foreach ($p['q'] as $t) if ($qty >= $t['q']) $u = (float)$t['p'];
  if (!empty($p['m2'])) return r2(r2($u * $k) * m2_area($it, $p['n'])); // cena za sztukę = stawka za m² × powierzchnia
  return r2($u * $k);
}

// wymiary w cm → powierzchnia w m² (zaokrąglona do 0,01; rozliczamy min. 1 m²)
function m2_area(array $it, string $name = ''): float {
  $w = (int)($it['w'] ?? 0); $h = (int)($it['h'] ?? 0);
  if ($w < 10 || $h < 10 || $w > 5000 || $h > 5000) throw new Exception('Podaj wymiary (szerokość i wysokość w cm): ' . $name);
  return max(1.0, round($w * $h / 10000, 2));
}

// tajny klucz do panelu zamówienia (link w mailu do pracowni); sekret z config.php – nie trzeba nic dodawać
function panel_key(string $no): string {
  $sec = (string)(cfg('panel_secret') ?: cfg('stripe_webhook') ?: cfg('stripe_secret'));
  if ($sec === '') return bin2hex(random_bytes(16)); // bez sekretu panel jest nieczynny
  return substr(hash_hmac('sha256', 'panel|' . $no, $sec), 0, 32);
}

function order_no(): string { return 'AP-' . date('ymd') . '-' . strtoupper(substr(bin2hex(random_bytes(3)), 0, 4)); }

// ——— Stripe (REST, bez biblioteki) ———
function stripe(string $method, string $path, array $params = [], ?string $idem = null): array {
  $ch = curl_init((string)cfg('stripe_api', 'https://api.stripe.com/v1/') . $path); // stripe_api – tylko do testów lokalnych
  curl_setopt_array($ch, [CURLOPT_RETURNTRANSFER => true, CURLOPT_USERPWD => cfg('stripe_secret') . ':', CURLOPT_CUSTOMREQUEST => $method, CURLOPT_TIMEOUT => 30,
    CURLOPT_HTTPHEADER => array_filter(['Stripe-Version: 2026-10-28.endive', $idem ? 'Idempotency-Key: ' . $idem : null]), CURLOPT_POSTFIELDS => $method === 'GET' ? null : http_build_query($params)]);
  $res = curl_exec($ch); $code = curl_getinfo($ch, CURLINFO_HTTP_CODE); $err = curl_error($ch); curl_close($ch);
  if ($res === false || !$code) throw new Exception('Brak połączenia z bramką płatności' . ($err ? " ($err)" : ''));
  $j = json_decode((string)$res, true) ?: [];
  if ($code >= 400) throw new Exception('Stripe: ' . ($j['error']['message'] ?? 'błąd ' . $code));
  return $j;
}
function stripe_verify(string $payload, string $header, string $secret): bool {
  $t = null; $v1 = [];
  foreach (explode(',', $header) as $part) { [$k, $v] = array_pad(explode('=', trim($part), 2), 2, ''); if ($k === 't') $t = $v; if ($k === 'v1') $v1[] = $v; }
  if (!$t || abs(time() - (int)$t) > 600) return false;
  $sig = hash_hmac('sha256', $t . '.' . $payload, $secret);
  foreach ($v1 as $s) if (hash_equals($sig, $s)) return true;
  return false;
}

// ——— maile (szablony z emails/, wysyłka mail() z domeny sklepu; załączniki PDF) ———
function tpl(string $name, array $vars): string {
  $h = (string)file_get_contents(API . '/emails/' . $name . '.html');
  if (preg_match('/<!--ITEMS-->(.*?)<!--\/ITEMS-->/s', $h, $m)) {
    $rows = ''; foreach ($vars['items'] ?? [] as $it) $rows .= strtr($m[1], $it);
    $h = str_replace($m[0], $rows, $h);
  }
  foreach (['DISC', 'RET', 'BRK', 'PRS', 'GEN', 'FIL', 'DIG', 'UPL', 'FRE'] as $blk) if (empty($vars['show_' . strtolower($blk)])) $h = preg_replace('/<!--' . $blk . '-->.*?<!--\/' . $blk . '-->/s', '', $h);
  $rep = []; foreach ($vars as $k => $v) if (is_scalar($v)) $rep['{{' . $k . '}}'] = htmlspecialchars((string)$v, ENT_QUOTES);
  return strtr($h, $rep);
}
function send_mail(string $to, string $subject, string $html, array $files = [], ?string $bcc = null, ?string $replyTo = null): bool {
  $from = cfg('mail_from', 'zamowienia@aiprints.pl'); $reply = ($replyTo && filter_var($replyTo, FILTER_VALIDATE_EMAIL)) ? $replyTo : cfg('mail_reply', 'kontakt@aiprints.pl');
  $b = 'b' . bin2hex(random_bytes(8));
  $hdr = "From: AiPrints.pl <$from>\r\nReply-To: $reply\r\nMIME-Version: 1.0\r\nContent-Type: multipart/mixed; boundary=\"$b\"\r\n" . ($bcc ? "Bcc: $bcc\r\n" : '');
  $body = "--$b\r\nContent-Type: text/html; charset=UTF-8\r\nContent-Transfer-Encoding: base64\r\n\r\n" . chunk_split(base64_encode($html));
  foreach ($files as $name => $path) if (is_file($path))
    $body .= "--$b\r\nContent-Type: " . (str_ends_with(strtolower($name), '.pdf') ? 'application/pdf' : 'application/octet-stream') . "; name=\"$name\"\r\nContent-Disposition: attachment; filename=\"$name\"\r\nContent-Transfer-Encoding: base64\r\n\r\n" . chunk_split(base64_encode((string)file_get_contents($path)));
  $body .= "--$b--";
  return mail($to, '=?UTF-8?B?' . base64_encode($subject) . '?=', $body, $hdr, '-f' . $from);
}

// Czy pozycja nie zmieści się w paczkomacie (gabaryt C 41×38×64 cm). Ta sama reguła co src/data/ship.js.
function too_big(array $it): bool {
  $RIGID = ['tablica-pcv-dibond', 'wydruk-wystawowy', 'wydruk-w-ramie', 'tablica-ogloszen', 'tablica-wejscie-zarzadca', 'tablica-dla-rodzicow', 'tablica-urzedowa-szkola', 'regulamin-porzadku'];
  $ALWAYS = ['potykacz-a1', 'baner-rekrutacja', 'plakaty-edukacyjne', 'pakiet-budynek', 'grafika-drzwi-wejsciowe', 'naklejki-podlogowe-gry', 'postacie-zagladajace-drzwi', 'plakat-w-ramie-owz', 'tablica-suchoscieralna-nadruk'];
  $ISO = ['A2' => [42, 59.4], 'A1' => [59.4, 84.1], 'A0' => [84.1, 118.9], 'B1' => [70, 100], 'B0' => [100, 141]];
  $slug = (string)($it['slug'] ?? ''); if (in_array($slug, $ALWAYS, true)) return true;
  $d = null;
  if (!empty($it['w']) && !empty($it['h'])) $d = [(float)$it['w'], (float)$it['h']];
  else { $o = (string)($it['opt'] ?? '');
    if (preg_match('/(\d+(?:[.,]\d+)?)\s*×\s*(\d+(?:[.,]\d+)?)/u', $o, $m)) $d = [(float)str_replace(',', '.', $m[1]), (float)str_replace(',', '.', $m[2])];
    elseif (preg_match('/\b(A[0-2]|B[01])\b/', $o, $m)) $d = $ISO[$m[1]]; }
  if (!$d) return false;
  return in_array($slug, $RIGID, true) ? max($d) > 60 : min($d) > 60;
}

// ——— anonimowe statystyki (bez ciasteczek, bez IP): dzienne liczniki zdarzeń ———
function ev_bump(string $e, string $p = '', string $s = 'srv'): void {
  try {
    $db = db(); $db->exec('CREATE TABLE IF NOT EXISTS ev (day TEXT, e TEXT, p TEXT, s TEXT, n INTEGER, PRIMARY KEY (day, e, p, s))');
    $k = [date('Y-m-d'), $e, $p, $s];
    $db->prepare('INSERT OR IGNORE INTO ev VALUES (?,?,?,?,0)')->execute($k);
    $db->prepare('UPDATE ev SET n=n+1 WHERE day=? AND e=? AND p=? AND s=?')->execute($k);
  } catch (Throwable $t) { }
}
// limit żądań z jednego IP (ochrona przed zalewaniem formularzy, maili i dysku); IP trzymamy tylko jako skrót, 24 h
function rate_limit(string $act, int $max, int $per = 3600): void {
  try {
    $db = db(); $db->exec('CREATE TABLE IF NOT EXISTS hits (act TEXT, ip TEXT, at INTEGER)');
    $ip = hash('sha256', ($_SERVER['REMOTE_ADDR'] ?? '') . '|' . (string)cfg('stripe_webhook', 'x')); $now = time();
    if (random_int(1, 50) === 1) $db->prepare('DELETE FROM hits WHERE at < ?')->execute([$now - 86400]);
    $n = $db->prepare('SELECT COUNT(*) FROM hits WHERE act=? AND ip=? AND at > ?'); $n->execute([$act, $ip, $now - $per]);
    if ((int)$n->fetchColumn() >= $max) fail('Zbyt wiele prób w krótkim czasie – spróbuj za chwilę albo zadzwoń: 609 040 274.', 429);
    $db->prepare('INSERT INTO hits VALUES (?,?,?)')->execute([$act, $ip, $now]);
  } catch (PDOException $e) { }
}
// tajny klucz do strony statystyk (link przychodzi mailem na skrzynkę pracowni)
function stats_key(): string {
  $sec = (string)(cfg('panel_secret') ?: cfg('stripe_webhook') ?: cfg('stripe_secret'));
  return $sec === '' ? bin2hex(random_bytes(16)) : substr(hash_hmac('sha256', 'stats|v1', $sec), 0, 32);
}

// ——— konto klienta (api/account.php) i kroki zamówienia (panel.php) ———
function acct_tables(): void {
  $db = db();
  $db->exec('CREATE TABLE IF NOT EXISTS login_codes (email TEXT PRIMARY KEY, h TEXT, exp INTEGER, tries INTEGER)');
  $db->exec('CREATE TABLE IF NOT EXISTS sessions (h TEXT PRIMARY KEY, email TEXT, exp INTEGER)');
}
function acct_email(): ?string {
  $t = (string)($_COOKIE['ap_s'] ?? ''); if (strlen($t) < 40) return null;
  acct_tables(); $st = db()->prepare('SELECT email, exp FROM sessions WHERE h=?'); $st->execute([hash('sha256', $t)]); $s = $st->fetch();
  return ($s && $s['exp'] > time()) ? $s['email'] : null;
}
// zamówienie dla klienta: token z maila albo sesja tego samego e-maila; nieopłacone niewidoczne
function acct_order(string $no, string $t, bool $session): ?array {
  if (!preg_match('/^AP-\d{6}-[A-Z0-9]{4}$/', $no)) return null;
  $st = db()->prepare('SELECT * FROM orders WHERE no=?'); $st->execute([$no]); $o = $st->fetch();
  if (!$o || in_array($o['status'], ['pending', 'expired', 'failed'], true)) return null;
  if ($t !== '' && hash_equals((string)$o['token'], $t)) return $o;
  if ($session && ($e = acct_email()) && mb_strtolower((string)$o['email']) === $e) return $o;
  return null;
}
function order_url(array $o): string {
  return rtrim((string)cfg('base_url', 'https://aiprints.pl/'), '/') . '/konto?no=' . rawurlencode($o['no']) . '&t=' . $o['token'] . '#zamowienie/' . $o['no'];
}
function proof_dir(string $no): string { return API . "/data/files/$no/proof"; }
function proof_file(string $no, int $v): ?string { $g = glob(proof_dir($no) . "/v$v.*") ?: []; return $g[0] ?? null; }
function ship_by(string $created = ''): string { // planowana wysyłka po akceptacji: 5–10 dni roboczych (bez weekendów i przerwy)
  $T = t_cfg(); $B = (array)($T['break'] ?? []); $X = (array)($T['xmas'] ?? []); $t = t_dzis();
  $od = t_robocze($t, 5, $B); $do = t_robocze($t, 10, $B);
  // personalizowane zamówione do XMAS.pers – obiecaliśmy wysyłkę przed przerwą
  if ($created !== '' && !empty($X['pers']) && substr($created, 0, 10) <= $X['pers'] && !empty($B['from']) && $do >= $B['from'] && $t < $B['from']) { $do = t_przed($B); if ($od > $do) $od = $do; return 'do ' . date('j.m', strtotime($do)); }
  return date('j.m', strtotime($od)) . '–' . date('j.m', strtotime($do));
}
// widok zamówienia dla klienta: kroki, projekt do akceptacji, przesyłka (bez danych wewnętrznych)
function order_view(array $o): array {
  $d = json_decode((string)$o['data'], true) ?: [];
  $pers = false; foreach ((array)($d['items'] ?? []) as $it) if (!empty($it['pers'])) $pers = true;
  $stage = match ($o['status']) { 'shipped' => 'shipped', 'ready' => 'ready', 'delivered' => 'delivered', default => (string)($d['stage'] ?? 'paid') };
  $base = rtrim((string)cfg('base_url', 'https://aiprints.pl/'), '/');
  $proofs = []; foreach ((array)($d['proofs'] ?? []) as $i => $p) $proofs[] = ['v' => $i + 1, 'at' => $p['at'] ?? '', 'note' => $p['note'] ?? '', 'img' => $base . '/api/account.php?a=img&no=' . rawurlencode($o['no']) . '&t=' . $o['token'] . '&v=' . ($i + 1), 'decision' => $p['decision'] ?? null];
  return ['no' => $o['no'], 't' => $o['token'], 'date' => $o['created'], 'status' => $o['status'], 'stage' => $stage, 'pers' => $pers,
    'items' => array_map(fn($i) => ['slug' => $i['slug'] ?? '', 'title' => $i['title'], 'qty' => (int)$i['qty'], 'price' => (float)$i['price'], 'lines' => (array)($i['lines'] ?? []), 'text' => (string)($i['text'] ?? '')], (array)($d['items'] ?? [])),
    'sub' => (float)($d['sub'] ?? 0), 'disc' => (float)($d['disc'] ?? 0), 'ship' => (float)($d['ship'] ?? 0), 'shipName' => (string)($d['shipName'] ?? ''), 'locker' => (string)($d['locker'] ?? ''), 'total' => (float)$o['total'],
    'shipping' => $d['shipping'] ?? null, 'proofs' => $proofs, 'shipBy' => (string)($d['shipBy'] ?? ''),
    'log' => array_map(fn($l) => ['at' => $l['at'], 'm' => $l['m']], array_slice((array)($d['log'] ?? []), -20)),
    'upload' => $base . '/pliki?no=' . rawurlencode($o['no']) . '&t=' . $o['token']];
}
// ——— newsletter: zapis z potwierdzeniem mailowym (używa api/newsletter.php i checkout.php) ———
function nl_subscribe(string $email, string $src): string {
  $email = mb_strtolower(trim($email));
  if (!filter_var($email, FILTER_VALIDATE_EMAIL) || mb_strlen($email) > 160) return 'bad';
  $db = db(); $db->exec('CREATE TABLE IF NOT EXISTS subscribers (email TEXT PRIMARY KEY, status TEXT, token TEXT, src TEXT, consent TEXT, created TEXT, confirmed TEXT, unsub TEXT, iph TEXT, synced TEXT)');
  $st = $db->prepare('SELECT * FROM subscribers WHERE email=?'); $st->execute([$email]); $s = $st->fetch();
  if ($s && $s['status'] === 'confirmed') return 'already';
  if ($s && $s['status'] === 'pending' && strtotime((string)$s['created']) > time() - 600) return 'sent'; // nie zasypujemy skrzynki
  $tok = bin2hex(random_bytes(16)); $iph = substr(hash('sha256', ($_SERVER['REMOTE_ADDR'] ?? '') . stats_key()), 0, 16);
  $consent = 'Chcę otrzymywać newsletter AiPrints.pl (nowości, pomysły na prezenty, rabaty) na podany adres e-mail. Zgodę mogę wycofać w każdej chwili.';
  $db->prepare('INSERT OR REPLACE INTO subscribers (email, status, token, src, consent, created, iph) VALUES (?,?,?,?,?,?,?)')->execute([$email, 'pending', $tok, $src, $consent, date('c'), $iph]);
  $base = rtrim((string)cfg('base_url', 'https://aiprints.pl/'), '/'); $code = (string)cfg('nl_code', 'WITAMY10');
  $html = tpl('newsletter', ['confirmUrl' => $base . '/api/newsletter.php?a=ok&t=' . $tok, 'welcome' => $code, 'welcomePct' => (string)(int)(codes()[$code] ?? 10)]);
  if (!send_mail($email, 'Potwierdź zapis do newslettera AiPrints.pl', $html)) return 'mailfail';
  ev_bump('nl', $src);
  return 'sent';
}

// ——— przypomnienie o nieopłaconym zamówieniu: JEDEN mail na zamówienie (zgoda kancelarii 12.2026) ———
// Wyzwalacz: api/remind.php (co godzinę z GitHub Actions) i ev.php (ruch na stronie), najwyżej raz na 10 min.
// Warunki: status pending/expired, 3–48 h od przejścia do płatności, 8:00–21:00, to najnowsze zamówienie z tego e-maila,
// ten e-mail nie dostał przypomnienia w ciągu 7 dni i nie wyłączył przypomnień (remind_off). Wyłączenie wszystkiego: 'remind' => false w config.php.
function remind_off_key(string $email): string {
  $sec = (string)(cfg('panel_secret') ?: cfg('stripe_webhook') ?: cfg('stripe_secret') ?: 'x');
  return substr(hash_hmac('sha256', 'remind-off|' . mb_strtolower($email), $sec), 0, 24);
}
function remind_candidates(): array {
  $db = db(); $db->exec('CREATE TABLE IF NOT EXISTS remind_off (email TEXT PRIMARY KEY, at TEXT)');
  $after = (float)cfg('remind_after_h', 3); $now = time();
  $st = $db->prepare("SELECT * FROM orders WHERE status IN ('pending','expired') AND created <= ? AND created >= ? ORDER BY created");
  $st->execute([date('c', (int)($now - $after * 3600)), date('c', $now - 48 * 3600)]);
  $out = [];
  foreach ($st->fetchAll() as $o) {
    $d = json_decode((string)$o['data'], true) ?: []; $e = mb_strtolower(trim((string)$o['email']));
    if (!empty($d['remind']) || !filter_var($e, FILTER_VALIDATE_EMAIL) || (float)$o['total'] <= 0) continue;
    $q = $db->prepare('SELECT 1 FROM remind_off WHERE email=?'); $q->execute([$e]); if ($q->fetch()) continue;
    // nowsze zamówienie z tego adresu (opłacone albo kolejna próba) – to stare pomijamy
    $q = $db->prepare('SELECT 1 FROM orders WHERE lower(email)=? AND created > ? AND no <> ?'); $q->execute([$e, $o['created'], $o['no']]); if ($q->fetch()) continue;
    // najwyżej jedno przypomnienie na adres w ciągu 7 dni
    $q = $db->prepare("SELECT data FROM orders WHERE lower(email)=? AND created >= ? AND no <> ?"); $q->execute([$e, date('c', $now - 7 * 86400), $o['no']]);
    foreach ($q->fetchAll() as $r) if (!empty((json_decode((string)$r['data'], true) ?: [])['remind'])) continue 2;
    $out[] = $o;
  }
  return $out;
}
// 9.12: pudełko premium i kartka z życzeniami jako pozycje w mailach (wcześniej były tylko w Stripe – suma w mailu się nie zgadzała)
function order_addons(array $d): array {
  $add = (array)($d['add'] ?? []); if (empty($add['box']) && empty($add['card'])) return [];
  $C = catalog(); $boxable = 0; $boxN = 0;
  foreach ((array)($d['items'] ?? []) as $r) { $p = $C['products'][$r['slug'] ?? ''] ?? null; if (!$p || empty($p['unit'])) { $boxable += (int)($r['qty'] ?? 1); if (!in_array($r['slug'] ?? '', NOBOX, true)) $boxN += (int)($r['qty'] ?? 1); } }
  if (!$boxable) return [];
  $out = [];
  if (!empty($add['box']) && $boxN) $out[] = ['title' => 'Pudełko premium z wkładką', 'qty' => $boxN, 'price' => (float)$C['add']['box']];
  if (!empty($add['card'])) $out[] = ['title' => 'Kartka z życzeniami', 'qty' => 1, 'price' => (float)$C['add']['card']];
  return $out;
}
function addon_mail_items(array $d): array {
  return array_map(fn($a) => ['{{item.title}}' => htmlspecialchars($a['title']), '{{item.lines}}' => '', '{{item.qty}}' => (string)$a['qty'], '{{item.price}}' => zl($a['price']), '{{item.sum}}' => zl($a['price'] * $a['qty']), '{{item.pers}}' => ''], order_addons($d));
}
function remind_mail(array $o): array {
  $d = json_decode((string)$o['data'], true) ?: []; $base = rtrim((string)cfg('base_url', 'https://aiprints.pl/'), '/');
  $items = [];
  foreach ((array)($d['items'] ?? []) as $it) $items[] = ['{{item.title}}' => htmlspecialchars((string)$it['title']), '{{item.lines}}' => !empty($it['lines']) ? htmlspecialchars(implode(' · ', array_map('strval', (array)$it['lines']))) . ' · ' : '', '{{item.qty}}' => (string)$it['qty'], '{{item.price}}' => zl((float)$it['price']), '{{item.sum}}' => zl((float)$it['price'] * (int)$it['qty']),
    '{{item.pers}}' => !empty($it['pers']) ? '<span style="font-size:12.5px;color:#7a5600">✎ Wykonany na Twoje zamówienie (personalizacja, Twoje pliki lub wymiary)</span>' : ''];
  $first = trim(explode(' ', trim((string)$o['name']))[0] ?? '');
  // zachęta (decyzja Artura 8.12): dostawa gratis przez 48 h od przypomnienia – resume.php odejmuje ją w płatności
  $ship = (float)($d['ship'] ?? 0); $free = $ship > 0 && cfg('remind_free_ship', true);
  $till = time() + 48 * 3600; $dni = ['niedzieli', 'poniedziałku', 'wtorku', 'środy', 'czwartku', 'piątku', 'soboty'];
  $vars = ['no' => $o['no'], 'hello' => $first !== '' ? "Cześć $first!" : 'Dzień dobry!', 'items' => $items, 'delivery' => (string)($d['shipName'] ?? '') . (!empty($d['locker']) ? ' ' . $d['locker'] : ''),
    'ship' => zl($free ? 0 : $ship), 'disc' => zl((float)($d['disc'] ?? 0)), 'total' => zl((float)$o['total'] - ($free ? $ship : 0)), 'show_disc' => (float)($d['disc'] ?? 0) > 0,
    'show_fre' => $free, 'shipWas' => zl($ship), 'freeTill' => $dni[(int)date('w', $till)] . ' ' . date('j.m', $till) . ', godz. ' . date('G:i', $till),
    'resumeUrl' => $base . '/api/resume.php?no=' . rawurlencode($o['no']) . '&t=' . $o['token'],
    'offUrl' => $base . '/api/remind.php?a=off&e=' . rawurlencode(mb_strtolower((string)$o['email'])) . '&k=' . remind_off_key((string)$o['email'])];
  return ['to' => (string)$o['email'], 'subject' => 'Twoje zamówienie ' . $o['no'] . ' czeka na płatność' . ($free ? ' – dostawa gratis przez 48 h' : ''), 'html' => tpl('przypomnienie', $vars), 'free' => $free];
}
function remind_run(): array {
  if (!cfg('remind', true)) return ['off' => true];
  [$h0, $h1] = (array)cfg('remind_hours', [8, 21]); $h = (int)date('G'); if ($h < $h0 || $h >= $h1) return ['night' => true]; // nie budzimy klientów
  $sent = 0;
  foreach (array_slice(remind_candidates(), 0, 20) as $o) {
    $m = remind_mail($o); $ok = send_mail($m['to'], $m['subject'], $m['html'], [], cfg('mail_archive') ?: null);
    $d = json_decode((string)$o['data'], true) ?: [];
    $d['remind'] = ['at' => date('c'), 'ok' => $ok, 'free' => $ok && $m['free'] ? date('c', time() + 48 * 3600) : null]; // zapis także przy błędzie – drugiej próby nie ma
    $d['log'][] = ['at' => date('c'), 'm' => $ok ? 'Wysłano przypomnienie o nieopłaconym zamówieniu (jedyne)' : 'Nie udało się wysłać przypomnienia o płatności'];
    db()->prepare('UPDATE orders SET data=? WHERE no=?')->execute([json_encode($d, JSON_UNESCAPED_UNICODE), $o['no']]);
    if ($ok) { $sent++; ev_bump('remind'); }
  }
  return ['sent' => $sent];
}
// uruchamiane „przy okazji” (ev.php, remind.php) – najwyżej raz na 10 minut
function remind_tick(): ?array {
  $lock = API . '/data/remind-run.txt';
  if (is_file($lock) && time() - filemtime($lock) < 600) return null;
  if (!is_dir(API . '/data')) @mkdir(API . '/data', 0750, true);
  @touch($lock);
  try { return remind_run(); } catch (Throwable $e) { error_log('remind: ' . $e->getMessage()); return ['error' => true]; }
}
// NIP do faktury: 10 cyfr + suma kontrolna (wagi 6,5,7,2,3,4,5,6,7)
function nip_ok(string $n): bool {
  if (!preg_match('/^\d{10}$/', $n)) return false;
  $w = [6, 5, 7, 2, 3, 4, 5, 6, 7]; $s = 0; foreach ($w as $i => $x) $s += $x * (int)$n[$i];
  return $s % 11 === (int)$n[9];
}
// adres z wykazu VAT („UL. OKRĘŻNA 98B, 41-500 CHORZÓW”) → ulica / kod / miasto
function nip_addr(string $a): array {
  $a = trim($a);
  if (preg_match('/^(.*),\s*(\d{2}-\d{3})\s+(.+)$/u', $a, $m)) return ['street' => trim($m[1]), 'zip' => $m[2], 'city' => trim($m[3])];
  return ['street' => $a, 'zip' => '', 'city' => ''];
}
// dane do faktury z kasy → zamówienie (paragon albo faktura na firmę)
function invoice_in(array $in): array {
  if (($in['doc'] ?? '') !== 'faktura') return ['doc' => 'paragon', 'nip' => '', 'firm' => ''];
  $t = fn($k, $n) => trim(mb_substr(preg_replace('/\s+/u', ' ', (string)($in['inv'][$k] ?? '')), 0, $n));
  $nip = preg_replace('/\D/', '', (string)($in['inv']['nip'] ?? ''));
  $f = ['doc' => 'faktura', 'nip' => $nip, 'firm' => $t('firm', 200), 'faddr' => ['street' => $t('street', 160), 'zip' => $t('zip', 10), 'city' => $t('city', 80)]];
  if (!nip_ok($nip)) fail('Sprawdź NIP do faktury – powinien mieć 10 cyfr');
  if ($f['firm'] === '' || $f['faddr']['street'] === '' || $f['faddr']['city'] === '' || !preg_match('/^\d{2}-\d{3}$/', $f['faddr']['zip'])) fail('Uzupełnij dane do faktury: nazwa firmy, ulica, kod pocztowy (00-000) i miasto');
  return $f;
}
// linijka „Dokument sprzedaży” w mailu do klienta
function doc_sale(array $d): string {
  if (empty($d['nip'])) return 'paragon';
  $a = (array)($d['faddr'] ?? []);
  return 'faktura VAT na firmę: ' . ($d['firm'] ?? '') . ', NIP ' . $d['nip'] . (!empty($a['street']) ? ', ' . $a['street'] . ', ' . ($a['zip'] ?? '') . ' ' . ($a['city'] ?? '') : '');
}
// jedna linijka do maila i panelu
function invoice_txt(array $d): string {
  if (empty($d['nip'])) return 'Paragon';
  $a = (array)($d['faddr'] ?? []);
  return 'FAKTURA na firmę: ' . ($d['firm'] ?? '') . ', NIP ' . $d['nip'] . (!empty($a['street']) ? ', ' . $a['street'] . ', ' . ($a['zip'] ?? '') . ' ' . ($a['city'] ?? '') : '');
}
