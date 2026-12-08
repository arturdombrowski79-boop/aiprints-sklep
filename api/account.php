<?php
// Konto klienta bez hasła: e-mail → 6-cyfrowy kod (10 min) → sesja 30 dni (ciasteczko HttpOnly).
// Zamówienie da się też otworzyć bez logowania linkiem z maila (no + token zamówienia).
//  POST a=code   {email, join?}      → wysyła kod (odpowiedź zawsze „ok” – nie zdradzamy, czy adres ma zamówienia);
//                                      join=true (strona „Przymierz zdjęcie”) – kod dla każdego adresu, osobny limit
//  POST a=verify {email, code}       → logowanie
//  GET  a=me                         → e-mail + lista zamówień
//  GET  a=order  &no[&t]             → jedno zamówienie (sesja albo token)
//  POST a=decide {no, t?, ok, note}  → akceptacja projektu albo prośba o poprawkę
//  GET  a=img    &no&t&v             → obraz projektu do akceptacji (link w mailu i w koncie)
//  POST a=logout
require __DIR__ . '/lib.php';
acct_tables();
$a = (string)($_GET['a'] ?? $_POST['a'] ?? '');
$in = $_SERVER['REQUEST_METHOD'] === 'POST' ? (json_decode((string)file_get_contents('php://input'), true) ?: $_POST) : [];
if ($a === '' && isset($in['a'])) $a = (string)$in['a'];

if ($a === 'img') {
  $o = acct_order((string)($_GET['no'] ?? ''), (string)($_GET['t'] ?? ''), false);
  if (!$o) { http_response_code(404); exit; }
  $f = proof_file($o['no'], (int)($_GET['v'] ?? 0));
  if (!$f) { http_response_code(404); exit; }
  header('Content-Type: ' . (mime_content_type($f) ?: 'image/jpeg')); header('Cache-Control: private, max-age=86400'); header('X-Robots-Tag: noindex');
  readfile($f); exit;
}

if ($a === 'code') {
  rate_limit('acct-code', 10);
  $email = mb_strtolower(trim((string)($in['email'] ?? '')));
  if (!filter_var($email, FILTER_VALIDATE_EMAIL)) fail('Podaj poprawny adres e-mail.');
  $st = db()->prepare("SELECT COUNT(*) FROM orders WHERE LOWER(email)=? AND status NOT IN ('pending','expired','failed')"); $st->execute([$email]);
  $join = !empty($in['join']) && cfg('open_signup', true); // 5.12: konto także bez zamówienia (podgląd zdjęcia na produktach)
  if ($join) rate_limit('acct-join', 6);
  if ($join || (int)$st->fetchColumn() > 0) { // kod tylko dla adresów z opłaconym zamówieniem (albo join); odpowiedź ta sama
    $code = (string)random_int(100000, 999999);
    db()->prepare('INSERT OR REPLACE INTO login_codes (email, h, exp, tries) VALUES (?,?,?,0)')->execute([$email, hash('sha256', $code . stats_key()), time() + 600]);
    send_mail($email, "Kod logowania: $code – AiPrints.pl", tpl('kod', ['code' => $code]));
  }
  out(['ok' => true]);
}

if ($a === 'verify') {
  rate_limit('acct-verify', 20);
  $email = mb_strtolower(trim((string)($in['email'] ?? ''))); $code = preg_replace('/\D/', '', (string)($in['code'] ?? ''));
  $st = db()->prepare('SELECT * FROM login_codes WHERE email=?'); $st->execute([$email]); $c = $st->fetch();
  if (!$c || $c['exp'] < time() || $c['tries'] >= 5) fail('Kod wygasł – wyślij nowy.', 400);
  if (!hash_equals($c['h'], hash('sha256', $code . stats_key()))) { db()->prepare('UPDATE login_codes SET tries=tries+1 WHERE email=?')->execute([$email]); fail('Nieprawidłowy kod.', 400); }
  db()->prepare('DELETE FROM login_codes WHERE email=?')->execute([$email]);
  $tok = bin2hex(random_bytes(32));
  db()->prepare('INSERT INTO sessions (h, email, exp) VALUES (?,?,?)')->execute([hash('sha256', $tok), $email, time() + 30 * 86400]);
  setcookie('ap_s', $tok, ['expires' => time() + 30 * 86400, 'path' => '/', 'secure' => !empty($_SERVER['HTTPS']), 'httponly' => true, 'samesite' => 'Lax']);
  out(['ok' => true, 'email' => $email]);
}

if ($a === 'logout') {
  if ($t = (string)($_COOKIE['ap_s'] ?? '')) db()->prepare('DELETE FROM sessions WHERE h=?')->execute([hash('sha256', $t)]);
  setcookie('ap_s', '', ['expires' => 1, 'path' => '/', 'secure' => !empty($_SERVER['HTTPS']), 'httponly' => true, 'samesite' => 'Lax']);
  out(['ok' => true]);
}

if ($a === 'me') {
  $email = acct_email();
  if (!$email) out(['email' => null]);
  $st = db()->prepare("SELECT * FROM orders WHERE LOWER(email)=? AND status NOT IN ('pending','expired','failed') ORDER BY created DESC LIMIT 100"); $st->execute([$email]);
  out(['email' => $email, 'orders' => array_map('order_view', $st->fetchAll())]);
}

if ($a === 'order') {
  $o = acct_order((string)($_GET['no'] ?? ''), (string)($_GET['t'] ?? ''), true);
  if (!$o) fail('Nie znaleziono zamówienia – zaloguj się adresem z zamówienia.', 404);
  out(['order' => order_view($o), 'email' => acct_email()]);
}

if ($a === 'decide') {
  rate_limit('acct-decide', 20);
  $o = acct_order((string)($in['no'] ?? ''), (string)($in['t'] ?? ''), true);
  if (!$o) fail('Nie znaleziono zamówienia.', 404);
  $d = json_decode($o['data'], true) ?: [];
  if (($d['stage'] ?? '') !== 'proof') fail('Ten projekt nie czeka już na akceptację – odśwież stronę.', 409);
  $okk = !empty($in['ok']); $note = mb_substr(trim((string)($in['note'] ?? '')), 0, 2000);
  if (!$okk && $note === '') fail('Napisz, co zmienić.');
  $v = count($d['proofs'] ?? []);
  $d['proofs'][$v - 1]['decision'] = ['ok' => $okk, 'note' => $note, 'at' => date('c')];
  $d['stage'] = $okk ? 'production' : 'fix';
  if ($okk) $d['shipBy'] = $d['shipBy'] ?? ship_by((string)$o['created']);
  $d['log'][] = ['at' => date('c'), 'm' => $okk ? "Klient zaakceptował projekt (wersja $v)" : "Klient prosi o poprawkę (wersja $v): $note"];
  db()->prepare('UPDATE orders SET data=? WHERE no=?')->execute([json_encode($d, JSON_UNESCAPED_UNICODE), $o['no']]);
  $first = explode(' ', trim($o['name'] ?: 'Kliencie'))[0];
  if ($okk) send_mail($o['email'], "Zaczynamy produkcję – zamówienie {$o['no']}", tpl('produkcja', ['no' => $o['no'], 'first' => $first, 'shipBy' => $d['shipBy'], 'orderUrl' => order_url($o)]), [], cfg('mail_archive') ?: null);
  $panel = rtrim((string)cfg('base_url', 'https://aiprints.pl/'), '/') . '/api/panel.php?no=' . rawurlencode($o['no']) . '&k=' . panel_key($o['no']);
  $h = fn($s) => htmlspecialchars((string)$s, ENT_QUOTES);
  send_mail((string)cfg('mail_shop', 'kontakt@aiprints.pl'), ($okk ? '✓ Projekt zaakceptowany – ' : '✎ Poprawka do projektu – ') . $o['no'],
    '<p><b>' . $h($o['name']) . '</b> (' . $h($o['email']) . ') ' . ($okk ? 'zaakceptował(a) projekt – można produkować.' : 'prosi o poprawkę:') . '</p>' . ($okk ? '' : '<blockquote style="border-left:3px solid #e85d24;padding-left:12px">' . nl2br($h($note)) . '</blockquote>') . '<p><a href="' . $h($panel) . '">Otwórz zamówienie ' . $h($o['no']) . '</a></p>');
  out(['ok' => true, 'order' => order_view(array_merge($o, ['data' => json_encode($d)]))]);
}

fail('Nieznana akcja', 400);
