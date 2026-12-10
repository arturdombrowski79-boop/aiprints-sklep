<?php
// „Dokończ płatność” z maila przypominającego: ta sama sesja Stripe, jeśli jeszcze otwarta, inaczej nowa sesja
// z zapisanymi pozycjami i cenami zamówienia (ceny jak w dniu zamówienia). Dostęp tokenem zamówienia.
require __DIR__ . '/lib.php';
$base = rtrim((string)cfg('base_url', 'https://aiprints.pl/'), '/');
$go = function (string $url): never { header('Location: ' . $url, true, 303); header('Cache-Control: no-store'); exit; };
$no = (string)($_GET['no'] ?? ''); $t = (string)($_GET['t'] ?? '');
if (!preg_match('/^AP-\d{6}-[A-Z0-9]{4}$/', $no)) $go($base . '/sklep');
$st = db()->prepare('SELECT * FROM orders WHERE no=?'); $st->execute([$no]); $o = $st->fetch();
if (!$o || strlen($t) < 20 || !hash_equals((string)$o['token'], $t)) $go($base . '/sklep');
if (!in_array($o['status'], ['pending', 'expired', 'failed'], true)) $go(order_url($o)); // już opłacone
if (strtotime((string)$o['created']) < time() - 14 * 86400 || !cfg('stripe_secret')) $go($base . '/sklep?platnosc=wygasla');
rate_limit('resume', 20);
$thanks = $base . "/dziekujemy?no=$no&t=" . $o['token'];
$d = json_decode((string)$o['data'], true) ?: [];
// dostawa gratis z przypomnienia (48 h): stara sesja ma w sobie dostawę, więc zawsze nowa sesja bez niej, a starą zamykamy
$free = !empty($d['remind']['free']) && time() <= strtotime((string)$d['remind']['free']) && (float)($d['ship'] ?? 0) > 0;
try {
  if ($o['session'] && $free) { try { stripe('POST', 'checkout/sessions/' . rawurlencode($o['session']) . '/expire'); } catch (Throwable $e) { } }
  elseif ($o['session']) { // stara sesja jeszcze działa → tam
    $s = stripe('GET', 'checkout/sessions/' . rawurlencode($o['session']));
    if (($s['status'] ?? '') === 'open' && !empty($s['url'])) $go($s['url']);
    if (($s['status'] ?? '') === 'complete') $go($thanks);
  }
  $C = catalog(); $li = []; $boxable = 0; $boxN = 0;
  if ($free) { $d['shipWas'] = (float)$d['ship']; $d['ship'] = 0.0; $d['total'] = r2((float)$d['total'] - $d['shipWas']); $d['log'][] = ['at' => date('c'), 'm' => 'Dostawa gratis z przypomnienia (−' . zl($d['shipWas']) . ')']; }
  foreach ((array)($d['items'] ?? []) as $r) {
    $desc = mb_substr(implode(' · ', array_map('strval', (array)($r['lines'] ?? []))), 0, 300);
    $li[] = ['quantity' => (int)$r['qty'], 'price_data' => ['currency' => 'pln', 'unit_amount' => (int)round((float)$r['price'] * 100), 'product_data' => array_filter(['name' => (string)$r['title'], 'description' => $desc ?: null])]];
    $p = $C['products'][$r['slug']] ?? null; if (!$p || empty($p['unit'])) { $boxable += (int)$r['qty']; if (!in_array($r['slug'], NOBOX, true)) $boxN += (int)$r['qty']; }
  }
  if (!$li) $go($base . '/sklep');
  if (!empty($d['add']['box']) && $boxN) $li[] = ['quantity' => $boxN, 'price_data' => ['currency' => 'pln', 'unit_amount' => $C['add']['box'] * 100, 'product_data' => ['name' => 'Pudełko premium z wkładką']]];
  if (!empty($d['add']['card']) && $boxable) $li[] = ['quantity' => 1, 'price_data' => ['currency' => 'pln', 'unit_amount' => $C['add']['card'] * 100, 'product_data' => ['name' => 'Kartka z życzeniami']]];
  $ship = (float)($d['ship'] ?? 0); $sn = (string)($d['shipName'] ?? '');
  if ($ship > 0) $li[] = ['quantity' => 1, 'price_data' => ['currency' => 'pln', 'unit_amount' => (int)round($ship * 100), 'product_data' => ['name' => 'Dostawa: ' . $sn . (!empty($d['locker']) ? ' (' . $d['locker'] . ')' : '')]]];
  $q = ['mode' => 'payment', 'currency' => 'pln', 'locale' => 'pl', 'integration_identifier' => 'aiprints-sklep-kqzwtrmb', 'customer_email' => $o['email'], 'client_reference_id' => $no, 'metadata' => ['no' => $no],
    'payment_intent_data' => ['description' => "Zamówienie $no", 'metadata' => ['no' => $no]], 'success_url' => $thanks, 'cancel_url' => $base . '/sklep?platnosc=anulowana', 'line_items' => $li];
  $n = time();
  if ((float)($d['disc'] ?? 0) > 0) { $cp = stripe('POST', 'coupons', ['amount_off' => (int)round((float)$d['disc'] * 100), 'currency' => 'pln', 'duration' => 'once', 'name' => 'Kod ' . ($d['code'] ?? '')], "coupon-$no-$n"); $q['discounts'] = [['coupon' => $cp['id']]]; }
  if (str_contains($sn, 'Kurier')) { $q['shipping_address_collection'] = ['allowed_countries' => ['PL']]; $q['phone_number_collection'] = ['enabled' => 'true']; }
  $s = stripe('POST', 'checkout/sessions', $q, "resume-$no-$n"); if (empty($s['url'])) throw new Exception('brak adresu sesji');
  $d['log'][] = ['at' => date('c'), 'm' => 'Klient wrócił do płatności z przypomnienia (nowa sesja płatności)'];
  db()->prepare("UPDATE orders SET session=?, status='pending', total=?, data=? WHERE no=?")->execute([$s['id'], (float)$d['total'], json_encode($d, JSON_UNESCAPED_UNICODE), $no]);
  ev_bump('resume');
  $go($s['url']);
} catch (Throwable $e) { error_log('resume: ' . $e->getMessage()); $go($base . '/kontakt?temat=' . rawurlencode("Płatność za zamówienie $no")); }
