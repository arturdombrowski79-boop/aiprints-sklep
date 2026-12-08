<?php
// Przypomnienie o nieopłaconym zamówieniu (jeden mail – logika w lib.php: remind_run).
//  GET                         → uruchomienie (co godzinę z GitHub Actions; najwyżej raz na 10 min) – zwraca tylko liczbę wysłanych
//  GET ?a=list&k=KLUCZ_STATYSTYK → lista zamówień, które dostałyby przypomnienie teraz (bez wysyłki)
//  GET ?a=off&e=EMAIL&k=…      → klient wyłącza przypomnienia o płatności (link w mailu)
require __DIR__ . '/lib.php';
header('X-Robots-Tag: noindex');
$a = (string)($_GET['a'] ?? '');

if ($a === 'off') {
  $e = mb_strtolower(trim((string)($_GET['e'] ?? '')));
  $ok = filter_var($e, FILTER_VALIDATE_EMAIL) && hash_equals(remind_off_key($e), (string)($_GET['k'] ?? ''));
  if ($ok) { db()->exec('CREATE TABLE IF NOT EXISTS remind_off (email TEXT PRIMARY KEY, at TEXT)'); db()->prepare('INSERT OR REPLACE INTO remind_off VALUES (?,?)')->execute([$e, date('c')]); }
  header('Content-Type: text/html; charset=utf-8');
  $t = $ok ? 'Przypomnienia wyłączone' : 'Link jest nieaktualny';
  echo '<!doctype html><html lang="pl"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>' . $t . ' – AiPrints.pl</title>'
    . '<body style="margin:0;background:#f3f3f2;font:16px/1.55 -apple-system,Segoe UI,Roboto,sans-serif;color:#141210"><main style="max-width:560px;margin:8vh auto;padding:32px;background:#fff;border-radius:28px;border:1px solid #e4e2de">'
    . '<a href="/"><img src="/img/logo.svg" alt="AiPrints.pl" height="28"></a><h1 style="font-size:30px;line-height:1.15;margin:26px 0 12px">' . $t . '</h1>'
    . ($ok ? '<p>Nie wyślemy już na <b>' . htmlspecialchars($e) . '</b> przypomnień o nieopłaconych zamówieniach. Wiadomości o opłaconych zamówieniach (potwierdzenie, projekt, wysyłka) będą przychodzić normalnie.</p>'
           : '<p>Nie udało się rozpoznać adresu. Napisz do nas: kontakt@aiprints.pl – wyłączymy przypomnienia ręcznie.</p>')
    . '<p style="margin-top:28px"><a href="/sklep" style="display:inline-block;background:#141210;color:#fff;text-decoration:none;padding:13px 24px;border-radius:999px;font-weight:600">Przejdź do sklepu</a></p></main></body></html>';
  exit;
}
if ($a === 'list') {
  if (!hash_equals(stats_key(), (string)($_GET['k'] ?? ''))) fail('Brak dostępu', 403);
  out(['enabled' => (bool)cfg('remind', true), 'hours' => '8–21', 'now' => array_map(fn($o) => ['no' => $o['no'], 'created' => $o['created'], 'email' => $o['email'], 'total' => (float)$o['total']], remind_candidates())]);
}
out(remind_tick() ?? ['skip' => true]);
