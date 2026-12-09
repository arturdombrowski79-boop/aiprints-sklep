<?php
// Stripe → serwer: potwierdzenie płatności, mail do klienta (z regulaminem PDF) i do sklepu.
require __DIR__ . '/lib.php';
$payload = (string)file_get_contents('php://input');
if (!stripe_verify($payload, $_SERVER['HTTP_STRIPE_SIGNATURE'] ?? '', (string)cfg('stripe_webhook'))) fail('Zły podpis', 400);
$ev = json_decode($payload, true); $type = $ev['type'] ?? ''; $s = $ev['data']['object'] ?? [];
try { db()->prepare('INSERT INTO events (id, created) VALUES (?, ?)')->execute([$ev['id'], date('c')]); } catch (Throwable $e) { out(['ok' => true, 'dup' => true]); }
$no = $s['client_reference_id'] ?? ($s['metadata']['no'] ?? '');
$st = db()->prepare('SELECT * FROM orders WHERE no=?'); $st->execute([$no]); $o = $st->fetch();
if (!$o) out(['ok' => true, 'unknown' => $no]);

// wygasła sesja liczy się tylko, gdy to bieżąca sesja zamówienia (po „Dokończ płatność” z przypomnienia jest nowa)
if ($type === 'checkout.session.expired' && $o['status'] === 'pending' && ($s['id'] ?? '') === (string)$o['session']) { db()->prepare("UPDATE orders SET status='expired' WHERE no=?")->execute([$no]); out(['ok' => true]); }
if ($type === 'checkout.session.async_payment_failed') { db()->prepare("UPDATE orders SET status='failed' WHERE no=?")->execute([$no]); out(['ok' => true]); }
$paid = ($type === 'checkout.session.completed' && ($s['payment_status'] ?? '') === 'paid') || $type === 'checkout.session.async_payment_succeeded';
if (!$paid || $o['status'] === 'paid') out(['ok' => true]);

$d = json_decode($o['data'], true);
$addr = $s['shipping_details']['address'] ?? ($s['collected_information']['shipping_details']['address'] ?? null);
if ($addr) $d['address'] = trim(($s['shipping_details']['name'] ?? $o['name']) . ', ' . ($addr['line1'] ?? '') . ' ' . ($addr['line2'] ?? '') . ', ' . ($addr['postal_code'] ?? '') . ' ' . ($addr['city'] ?? ''));
$d['payment'] = ['intent' => $s['payment_intent'] ?? null, 'method' => $s['payment_method_types'][0] ?? null, 'amount' => ($s['amount_total'] ?? 0) / 100];
if (!empty($d['remind'])) { ev_bump('remind_paid'); $d['log'][] = ['at' => date('c'), 'm' => 'Opłacone po przypomnieniu']; }
db()->prepare("UPDATE orders SET status='paid', paid=?, data=? WHERE no=?")->execute([date('c'), json_encode($d, JSON_UNESCAPED_UNICODE), $no]);

// mail do klienta: potwierdzenie zawarcia umowy na trwałym nośniku + regulamin (i formularz, gdy są produkty bez personalizacji)
$anyRet = false; $anyPers = false; $anyFiles = false; $items = [];
foreach ($d['items'] as $it) {
  if (!$it['pers']) $anyRet = true; elseif (($it['kind'] ?? 'gift') === 'files') $anyFiles = true; else $anyPers = true;
  $items[] = ['{{item.title}}' => htmlspecialchars($it['title']), '{{item.lines}}' => $it['lines'] ? htmlspecialchars(implode(' · ', $it['lines'])) . ' · ' : '', '{{item.qty}}' => (string)$it['qty'], '{{item.price}}' => zl($it['price']), '{{item.sum}}' => zl($it['price'] * $it['qty']),
    '{{item.pers}}' => $it['pers'] ? '<span style="font-size:12.5px;color:#7a5600">✎ Wykonany na Twoje zamówienie (personalizacja, Twoje pliki lub wymiary) – bez prawa odstąpienia (art. 38 ust. 1 pkt 3 u.p.k.)</span>' : '<span style="font-size:12.5px;color:#1f6b46">↺ Bez personalizacji – 14 dni na odstąpienie od umowy</span>'];
}
$items = array_merge($items, addon_mail_items($d)); // pudełko / kartka – żeby suma w mailu się zgadzała
// termin wysyłki liczony tak samo jak na karcie produktu (api/terminy.php = src/scripts/terminy.js), od dnia płatności
$tz = t_zamowienie($d['items']);
$allDig = (bool)$d['items']; foreach ($d['items'] as $it) if (t_kind($it) !== 'video') $allDig = false; // sam montaż filmu – nic nie wysyłamy, gotowy film linkiem
$d['eta'] = ['od' => $tz['od'], 'do' => $tz['do'], 'kind' => $tz['kind']];
db()->prepare('UPDATE orders SET data=? WHERE no=?')->execute([json_encode($d, JSON_UNESCAPED_UNICODE), $no]);
$vars = ['no' => $no, 'orderUrl' => order_url($o), 'first' => explode(' ', trim($o['name'] ?: 'Kliencie'))[0], 'date' => date('d.m.Y', strtotime($o['created'])), 'pay' => 'online',
  'delivery' => $d['shipName'] . ($d['locker'] ? ' ' . $d['locker'] : ''), 'ship' => zl($d['ship']), 'disc' => zl($d['disc']), 'total' => zl($d['total']), 'address' => $d['address'] ?? ($d['locker'] ? 'Paczkomat ' . $d['locker'] : 'Chorzów, ul. Okrężna 98B'),
  'proofBy' => t_fmt(t_robocze(t_dzis(), 2, (array)(t_cfg()['break'] ?? []))), 'shipWhen' => $tz['tekst'], 'shipNote' => $tz['uwaga'], 'breakNote' => cfg('break_note', ''), 'items' => $items, 'show_disc' => $d['disc'] > 0, 'show_ret' => $anyRet, 'show_brk' => (bool)cfg('break_note', ''), 'show_prs' => $anyPers && !$allDig, 'show_fil' => $anyFiles && !$anyPers && !$allDig, 'show_gen' => !$anyPers && !$anyFiles && !$allDig, 'show_dig' => $allDig, 'show_upl' => $anyFiles, 'upload' => rtrim((string)cfg('base_url', 'https://aiprints.pl/'), '/') . '/pliki?no=' . rawurlencode($no) . '&t=' . $o['token']];
$vars['docSale'] = doc_sale($d); // paragon albo faktura z danymi firmy (wybór klienta w kasie)
if ($allDig) $vars = array_merge($vars, ['delivery' => 'bez wysyłki – link do pobrania', 'address' => 'nie dotyczy – gotowy film wyślemy linkiem na ten e-mail', 'show_upl' => true]); // usługa elektroniczna
$files = ['Regulamin-AiPrints.pdf' => API . '/../docs/regulamin-aiprints.pdf'];
if ($anyRet) $files['Formularz-odstapienia.pdf'] = API . '/../docs/formularz-odstapienia.pdf';
send_mail($o['email'], "Zamówienie $no przyjęte – potwierdzenie", tpl('potwierdzenie', $vars), $files, cfg('mail_archive') ?: null);

// powiadomienie do pracowni
$h = "<h2>Nowe zamówienie $no – " . zl($d['total']) . "</h2><p>" . htmlspecialchars($o['name']) . " · " . htmlspecialchars($o['email']) . " · " . htmlspecialchars($o['phone']) . "<br>" . htmlspecialchars($vars['delivery']) . " · " . htmlspecialchars($vars['address']) . '<br><b>Dokument: ' . htmlspecialchars(invoice_txt($d)) . '</b>' . "</p><ol>";
foreach ($d['items'] as $i => $it) $h .= '<li><b>' . htmlspecialchars($it['title']) . "</b> × {$it['qty']} – " . zl($it['price']) . '<br>' . htmlspecialchars(implode(' · ', $it['lines'])) . ($it['text'] ? '<br>Tekst: „' . htmlspecialchars($it['text']) . '”' : '') . ($it['notes'] ? '<br>Uwagi: ' . htmlspecialchars($it['notes']) . '' : '') . ($it['pers'] ? '' : '<br><i>bez personalizacji</i>') . "</li>";
foreach (order_addons($d) as $a) $h .= '<li><b>' . htmlspecialchars($a['title']) . "</b> × {$a['qty']} – " . zl($a['price']) . '</li>';
$panel = rtrim((string)cfg('base_url', 'https://aiprints.pl/'), '/') . '/api/panel.php?no=' . rawurlencode($no) . '&k=' . panel_key($no);
$h .= '</ol><p><a href="' . htmlspecialchars($panel) . '" style="display:inline-block;background:#141210;color:#fff;padding:12px 20px;border-radius:99px;text-decoration:none;font-weight:600">Otwórz zamówienie – pliki i wysyłka</a></p><p style="font-size:12px;color:#777">Link jest tylko dla pracowni – nie przekazuj go dalej.</p>';
send_mail((string)cfg('mail_shop', 'kontakt@aiprints.pl'), "Nowe zamówienie $no (" . zl($d['total']) . ')', $h);
out(['ok' => true]);
