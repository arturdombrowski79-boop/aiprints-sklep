<?php
// Panel jednego zamówienia dla pracowni – otwierany tajnym linkiem z maila „Nowe zamówienie”.
// Pobieranie plików klienta, numer przesyłki + mail „Wysłane”, mail „Gotowe do odbioru”.
require __DIR__ . '/lib.php';
header('Content-Type: text/html; charset=utf-8');
header('X-Robots-Tag: noindex, nofollow');

$no = (string)($_REQUEST['no'] ?? '');
if (!preg_match('/^AP-\d{6}-[A-Z0-9]{4}$/', $no) || !hash_equals(panel_key($no), (string)($_REQUEST['k'] ?? ''))) { http_response_code(403); exit('Brak dostępu – użyj linku z maila o zamówieniu.'); }
// ——— drugi krok: kod na skrzynkę pracowni, przeglądarka zapamiętana na 30 dni (ciasteczko ap_p) ———
panel_gate($no);
function panel_gate(string $no): void {
  $db = db();
  $db->exec('CREATE TABLE IF NOT EXISTS panel_sessions (h TEXT PRIMARY KEY, exp INTEGER)');
  $db->exec('CREATE TABLE IF NOT EXISTS panel_codes (id TEXT PRIMARY KEY, h TEXT, exp INTEGER, tries INTEGER)');
  $c = (string)($_COOKIE['ap_p'] ?? '');
  if (strlen($c) === 64) {
    $st = $db->prepare('SELECT exp FROM panel_sessions WHERE h=?'); $st->execute([hash('sha256', $c)]);
    if ((int)$st->fetchColumn() > time()) return;
  }
  $self = 'panel.php?no=' . rawurlencode($no) . '&k=' . panel_key($no);
  $msg = ''; $sent = false; $now = time();
  $act = (string)($_POST['pg'] ?? '');
  if ($act === 'send') {
    rate_limit('panel-code', 5);
    $code = (string)random_int(100000, 999999);
    $db->prepare('INSERT OR REPLACE INTO panel_codes VALUES (?,?,?,0)')->execute(['panel', hash('sha256', $code . stats_key()), $now + 600]);
    $to = (string)cfg('mail_shop', 'kontakt@aiprints.pl');
    send_mail($to, "Kod do panelu zamówień: $code",
      '<p style="font-family:Arial,sans-serif;font-size:15px">Kod do panelu zamówień AiPrints.pl:</p><p style="font-family:Arial,sans-serif;font-size:32px;font-weight:bold;letter-spacing:6px">' . $code . '</p><p style="font-family:Arial,sans-serif;font-size:13px;color:#5c6064">Ważny 10 minut. Jeśli to nie Ty otwierałeś panel (zamówienie ' . htmlspecialchars($no) . '), zignoruj tę wiadomość – bez kodu nikt nie wejdzie.</p>');
    $sent = true; $msg = 'Wysłaliśmy kod na ' . htmlspecialchars($to) . '.';
  } elseif ($act === 'verify') {
    rate_limit('panel-verify', 20);
    $st = $db->prepare('SELECT * FROM panel_codes WHERE id=?'); $st->execute(['panel']); $r = $st->fetch();
    $in = preg_replace('/\D/', '', (string)($_POST['code'] ?? ''));
    if (!$r || $r['exp'] < $now || $r['tries'] >= 5) { $msg = 'Kod wygasł – wyślij nowy.'; }
    elseif (!hash_equals($r['h'], hash('sha256', $in . stats_key()))) { $db->prepare('UPDATE panel_codes SET tries=tries+1 WHERE id=?')->execute(['panel']); $msg = 'Nieprawidłowy kod.'; $sent = true; }
    else {
      $db->prepare('DELETE FROM panel_codes WHERE id=?')->execute(['panel']);
      $db->prepare('DELETE FROM panel_sessions WHERE exp < ?')->execute([$now]);
      $t = bin2hex(random_bytes(32)); $exp = $now + 30 * 86400;
      $db->prepare('INSERT INTO panel_sessions VALUES (?,?)')->execute([hash('sha256', $t), $exp]);
      setcookie('ap_p', $t, ['expires' => $exp, 'path' => '/api/', 'secure' => true, 'httponly' => true, 'samesite' => 'Lax']);
      header('Location: ' . $self, true, 303); exit;
    }
  }
  http_response_code(401); header('Cache-Control: no-store');
  $form = $sent
    ? '<form method="post"><input type="hidden" name="pg" value="verify"><input name="code" inputmode="numeric" autocomplete="one-time-code" maxlength="6" placeholder="6 cyfr" autofocus style="font-size:28px;letter-spacing:6px;width:9em;padding:10px;border:1px solid #ccc;border-radius:10px"> <button style="font-size:17px;padding:12px 20px;border:0;border-radius:10px;background:#111;color:#fff">Wejdź</button></form><form method="post" style="margin-top:14px"><input type="hidden" name="pg" value="send"><button style="background:none;border:0;color:#E85D24;text-decoration:underline;font-size:14px">Wyślij nowy kod</button></form>'
    : '<form method="post"><input type="hidden" name="pg" value="send"><button style="font-size:17px;padding:12px 20px;border:0;border-radius:10px;background:#111;color:#fff">Wyślij kod na skrzynkę pracowni</button></form>';
  echo '<!doctype html><html lang="pl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>Panel – potwierdź</title></head><body style="font-family:Arial,sans-serif;max-width:460px;margin:60px auto;padding:0 20px;color:#111"><h1 style="font-size:22px">Panel zamówienia ' . htmlspecialchars($no) . '</h1><p style="color:#5c6064">Dla bezpieczeństwa potwierdź, że to Ty. Kod przyjdzie na skrzynkę pracowni; ta przeglądarka zostanie zapamiętana na 30 dni.</p>' . ($msg ? '<p style="font-weight:bold">' . $msg . '</p>' : '') . $form . '</body></html>';
  exit;
}
$st = db()->prepare('SELECT * FROM orders WHERE no=?'); $st->execute([$no]); $o = $st->fetch();
if (!$o) { http_response_code(404); exit('Nie znaleziono zamówienia.'); }
$d = json_decode($o['data'], true) ?: [];
$self = 'panel.php?no=' . rawurlencode($no) . '&k=' . panel_key($no);
$esc = fn($s) => htmlspecialchars((string)$s, ENT_QUOTES);

// ——— pliki klienta ———
$item_files = function (int $i) use ($no): array {
  $f = API . "/data/files/$no/item-$i.json"; if (!is_file($f)) return [];
  $a = json_decode((string)file_get_contents($f), true) ?: []; $out = [];
  foreach (['photo' => 'zdjecie', 'logo' => 'logo'] as $k => $n) if (!empty($a['files'][$k])) $out["$n"] = $a['files'][$k];
  if (!empty($a['design']['previews'])) foreach ($a['design']['previews'] as $side => $u) $out["projekt-$side"] = $u;
  if (!empty($a['design']['sides'])) { $j = 0; foreach ($a['design']['sides'] as $side => $obj) foreach ((array)($obj['objects'] ?? []) as $ob) if (($ob['type'] ?? '') === 'image' && str_starts_with((string)($ob['src'] ?? ''), 'data:')) $out['grafika-' . $side . '-' . (++$j)] = $ob['src']; }
  return $out;
};
if (isset($_GET['f'], $_GET['i'])) {
  $all = $item_files((int)$_GET['i']); $name = (string)$_GET['f'];
  if (!isset($all[$name]) || !preg_match('#^data:([a-z0-9.+/-]+);base64,(.*)$#is', $all[$name], $m)) { http_response_code(404); exit('Brak pliku.'); }
  $ext = ['image/jpeg' => 'jpg', 'image/png' => 'png', 'image/webp' => 'webp', 'image/svg+xml' => 'svg', 'application/pdf' => 'pdf', 'image/gif' => 'gif'][strtolower($m[1])] ?? 'bin';
  header('Content-Type: application/octet-stream');
  header('Content-Disposition: attachment; filename="' . $no . '-poz' . ((int)$_GET['i'] + 1) . '-' . $name . '.' . $ext . '"');
  echo base64_decode($m[2]); exit;
}

// pliki przesłane przez klienta po zamówieniu (upload.php) – pobieranie bez ładowania do pamięci
$updir = API . "/data/files/$no/up";
$uploaded = []; foreach (glob("$updir/*") ?: [] as $f) if (!str_ends_with($f, '.part')) $uploaded[basename($f)] = filesize($f);
if (isset($_GET['u']) && isset($uploaded[(string)$_GET['u']])) {
  $f = "$updir/" . basename((string)$_GET['u']);
  header('Content-Type: application/octet-stream'); header('Content-Length: ' . filesize($f));
  header('Content-Disposition: attachment; filename="' . $no . '-' . basename($f) . '"'); readfile($f); exit;
}
if (isset($_GET['zip']) && $uploaded && class_exists('ZipArchive')) {
  $tmp = tempnam(sys_get_temp_dir(), 'zip'); $z = new ZipArchive(); $z->open($tmp, ZipArchive::OVERWRITE);
  foreach ($uploaded as $n => $_) $z->addFile("$updir/$n", $n); $z->close();
  header('Content-Type: application/zip'); header('Content-Length: ' . filesize($tmp)); header('Content-Disposition: attachment; filename="' . $no . '-pliki.zip"');
  readfile($tmp); unlink($tmp); exit;
}

// ——— akcje ———
const CARRIERS = ['InPost' => 'https://inpost.pl/sledzenie-przesylek?number=', 'DPD' => 'https://tracktrace.dpd.com.pl/parcelDetails?typ=1&p1=', 'DHL' => 'https://www.dhl.com/pl-pl/home/sledzenie.html?tracking-id=', 'GLS' => 'https://gls-group.com/PL/pl/sledzenie-paczek?match=', 'UPS' => 'https://www.ups.com/track?loc=pl_PL&tracknum=', 'Poczta Polska' => 'https://emonitoring.poczta-polska.pl/?numer=', 'FedEx' => 'https://www.fedex.com/fedextrack/?trknbr='];
$msg = '';
if ($_SERVER['REQUEST_METHOD'] === 'POST') {
  $first = explode(' ', trim($o['name'] ?: 'Kliencie'))[0];
  if (($_POST['a'] ?? '') === 'ship') {
    $car = isset(CARRIERS[$_POST['carrier'] ?? '']) ? $_POST['carrier'] : 'InPost';
    $tr = preg_replace('/[^A-Za-z0-9-]/', '', (string)($_POST['tracking'] ?? ''));
    if (strlen($tr) < 6) $msg = 'Wpisz numer przesyłki.';
    else {
      $d['shipping'] = ['carrier' => $car, 'tracking' => $tr, 'at' => date('c')]; $d['log'][] = ['at' => date('c'), 'm' => "Paczka wysłana: $car $tr"];
      db()->prepare("UPDATE orders SET status='shipped', data=? WHERE no=?")->execute([json_encode($d, JSON_UNESCAPED_UNICODE), $no]);
      $ok = send_mail($o['email'], "Twoja paczka jest w drodze – $no", tpl('wyslane', ['no' => $no, 'first' => $first, 'carrier' => $car, 'tracking' => $tr, 'trackUrl' => CARRIERS[$car] . rawurlencode($tr)]), [], cfg('mail_archive') ?: null);
      $o['status'] = 'shipped'; $msg = $ok ? "Wysłano mail do klienta ($car, $tr)." : 'Status zapisany, ale mail się nie wysłał – sprawdź pocztę na serwerze.';
    }
  } elseif (($_POST['a'] ?? '') === 'stage' && in_array($_POST['s'] ?? '', ['design', 'production'], true)) {
    $sg = $_POST['s']; $d['stage'] = $sg; $d['log'][] = ['at' => date('c'), 'm' => $sg === 'design' ? 'Pracownia przygotowuje projekt' : 'Zamówienie w produkcji'];
    if ($sg === 'production') $d['shipBy'] = $d['shipBy'] ?? ship_by((string)$o['created']);
    db()->prepare('UPDATE orders SET data=? WHERE no=?')->execute([json_encode($d, JSON_UNESCAPED_UNICODE), $no]);
    $ok = true; if ($sg === 'production' && !empty($_POST['mail'])) $ok = send_mail($o['email'], "Zaczynamy produkcję – zamówienie $no", tpl('produkcja', ['no' => $no, 'first' => $first, 'shipBy' => $d['shipBy'], 'orderUrl' => order_url($o)]), [], cfg('mail_archive') ?: null);
    $msg = ($sg === 'design' ? 'Krok: przygotowujemy projekt (klient widzi to w koncie).' : 'Krok: w produkcji.') . ($sg === 'production' && !empty($_POST['mail']) ? ($ok ? ' Wysłano mail do klienta.' : ' Mail się nie wysłał.') : '');
  } elseif (($_POST['a'] ?? '') === 'proof') {
    $f = $_FILES['img'] ?? null; $types = ['image/jpeg' => 'jpg', 'image/png' => 'png', 'image/webp' => 'webp'];
    $mime = $f && is_uploaded_file($f['tmp_name']) ? (mime_content_type($f['tmp_name']) ?: '') : '';
    if (!$f || $f['error'] !== UPLOAD_ERR_OK || !isset($types[$mime])) $msg = 'Wybierz obraz projektu (JPG, PNG lub WebP – zrzut ekranu albo eksport z programu).';
    elseif ($f['size'] > 15 * 1048576) $msg = 'Plik za duży – maks. 15 MB (wystarczy JPG ok. 2000 px).';
    else {
      $v = count($d['proofs'] ?? []) + 1; @mkdir(proof_dir($no), 0750, true);
      move_uploaded_file($f['tmp_name'], proof_dir($no) . "/v$v." . $types[$mime]);
      $note = mb_substr(trim((string)($_POST['note'] ?? '')), 0, 1000);
      $d['proofs'][] = ['at' => date('c'), 'note' => $note]; $d['stage'] = 'proof';
      $d['log'][] = ['at' => date('c'), 'm' => "Projekt do akceptacji – wersja $v"];
      db()->prepare('UPDATE orders SET data=? WHERE no=?')->execute([json_encode($d, JSON_UNESCAPED_UNICODE), $no]);
      $img = rtrim((string)cfg('base_url', 'https://aiprints.pl/'), '/') . '/api/account.php?a=img&no=' . rawurlencode($no) . '&t=' . $o['token'] . "&v=$v";
      $ok = send_mail($o['email'], "Twój projekt jest gotowy – zamówienie $no", tpl('projekt', ['no' => $no, 'first' => $first, 'proofImg' => $img, 'orderUrl' => order_url($o)]), [], cfg('mail_archive') ?: null);
      $msg = $ok ? "Projekt (wersja $v) wysłany klientowi do akceptacji." : 'Projekt zapisany w koncie klienta, ale mail się nie wysłał – sprawdź pocztę na serwerze.';
    }
  } elseif (($_POST['a'] ?? '') === 'msg') {
    $txt = trim(str_replace("\r", '', mb_substr((string)($_POST['msg'] ?? ''), 0, 3000)));
    if (mb_strlen($txt) < 3) $msg = 'Wpisz treść wiadomości do klienta.';
    else {
      $ok = send_mail($o['email'], "Wiadomość w sprawie zamówienia $no", tpl('wiadomosc', ['no' => $no, 'first' => $first, 'msg' => $txt, 'orderUrl' => order_url($o)]), [], cfg('mail_archive') ?: null);
      $d['msgs'][] = ['at' => date('c'), 'text' => $txt, 'sent' => $ok];
      $d['log'][] = ['at' => date('c'), 'm' => 'Wiadomość od pracowni: ' . $txt];
      db()->prepare('UPDATE orders SET data=? WHERE no=?')->execute([json_encode($d, JSON_UNESCAPED_UNICODE), $no]);
      $msg = $ok ? 'Wiadomość wysłana do klienta (temat: „Wiadomość w sprawie zamówienia ' . $no . '”) i zapisana w historii.' : 'Wiadomość zapisana w historii, ale mail się nie wysłał – sprawdź pocztę na serwerze.';
    }
  } elseif (($_POST['a'] ?? '') === 'email') {
    // zmiana adresu klienta (np. stary adres nieaktywny) – kolejne maile z panelu idą już na nowy
    $ne = mb_strtolower(trim((string)($_POST['email'] ?? '')));
    if (!filter_var($ne, FILTER_VALIDATE_EMAIL) || mb_strlen($ne) > 160) $msg = 'Wpisz poprawny adres e-mail.';
    elseif ($ne === mb_strtolower((string)$o['email'])) $msg = 'To ten sam adres.';
    else {
      $old = (string)$o['email']; $d['emails'][] = ['at' => date('c'), 'old' => $old, 'new' => $ne];
      $d['log'][] = ['at' => date('c'), 'm' => "Zmiana e-maila klienta: $old → $ne"];
      db()->prepare('UPDATE orders SET email=?, data=? WHERE no=?')->execute([$ne, json_encode($d, JSON_UNESCAPED_UNICODE), $no]);
      $o['email'] = $ne; $msg = "Adres klienta zmieniony na $ne. Kolejne maile (wiadomość, projekt, wysyłka) pójdą na nowy adres; klient zaloguje się w /konto nowym adresem.";
    }
  } elseif (($_POST['a'] ?? '') === 'code') {
    $k = strtoupper(preg_replace('/[^A-Za-z0-9_-]/', '', (string)($_POST['k'] ?? ''))); $pc = (float)str_replace(',', '.', (string)($_POST['p'] ?? '0'));
    $file = is_file(CODES_FILE) ? (array)json_decode((string)file_get_contents(CODES_FILE), true) : [];
    if ($k === '' || strlen($k) > 40) $msg = 'Wpisz kod (litery i cyfry).';
    elseif (!empty($_POST['del'])) { unset($file[$k]); $msg = codes_save($file) ? (isset(cfg('codes', [])[$k]) ? "Kod $k jest też w config.php – tam usuwa się go przez SSH." : "Usunięto kod $k.") : 'Nie udało się zapisać.'; }
    elseif ($pc <= 0 || $pc >= 100) $msg = 'Rabat od 1 do 99%.';
    else { $file[$k] = $pc; $msg = codes_save($file) ? "Kod $k = $pc% zapisany – działa od razu." : 'Nie udało się zapisać.'; }
  } elseif (($_POST['a'] ?? '') === 'ready') {
    $d['shipping'] = ['carrier' => 'Odbiór w pracowni', 'tracking' => '', 'at' => date('c')]; $d['log'][] = ['at' => date('c'), 'm' => 'Gotowe do odbioru w pracowni'];
    db()->prepare("UPDATE orders SET status='ready', data=? WHERE no=?")->execute([json_encode($d, JSON_UNESCAPED_UNICODE), $no]);
    $ok = send_mail($o['email'], "Zamówienie $no gotowe do odbioru", tpl('odbior', ['no' => $no, 'first' => $first]), [], cfg('mail_archive') ?: null);
    $o['status'] = 'ready'; $msg = $ok ? 'Wysłano mail „Gotowe do odbioru”.' : 'Status zapisany, ale mail się nie wysłał.';
  }
}

$ST = ['pending' => 'czeka na płatność', 'paid' => 'opłacone', 'shipped' => 'wysłane', 'ready' => 'gotowe do odbioru', 'failed' => 'płatność nieudana', 'expired' => 'nieopłacone (wygasło)'];
$pickup = (float)($d['ship'] ?? 1) == 0 && str_contains((string)($d['shipName'] ?? ''), 'Odbiór');
?><!doctype html><html lang="pl"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title><?= $esc($no) ?> – panel</title>
<style>body{font:15px/1.5 system-ui,-apple-system,Segoe UI,sans-serif;background:#f3f3f2;color:#141210;margin:0;padding:24px}main{max-width:760px;margin:auto}.c{background:#fff;border:1px solid #e4e2de;border-radius:18px;padding:20px 22px;margin:14px 0}h1{font-size:26px;margin:0}h2{font-size:17px;margin:0 0 10px}.m{color:#6b6661;font-size:13.5px}a.b,button{display:inline-block;background:#141210;color:#fff;border:0;border-radius:99px;padding:10px 18px;font:600 14px system-ui;text-decoration:none;cursor:pointer}a.f{display:inline-block;border:1px solid #d6d3ce;border-radius:99px;padding:6px 12px;margin:4px 6px 0 0;color:#141210;text-decoration:none;font-size:13.5px}select,input{font:15px system-ui;padding:10px 12px;border:1px solid #d6d3ce;border-radius:12px}.ok{background:#e8f5ec;border-color:#b9dfc6}.st{display:inline-block;background:#f0eee9;border-radius:99px;padding:3px 10px;font-size:13px}</style></head><body><main>
<p class="m">AiPrints.pl · panel zamówienia (link tylko dla pracowni – nie przekazuj go dalej)</p>
<h1><?= $esc($no) ?> <span class="st"><?= $esc($ST[$o['status']] ?? $o['status']) ?></span></h1>
<?php if ($msg): ?><div class="c ok"><?= $esc($msg) ?></div><?php endif; ?>
<div class="c"><h2>Klient</h2><?= $esc($o['name']) ?> · <a href="mailto:<?= $esc($o['email']) ?>"><?= $esc($o['email']) ?></a> · <?= $esc($o['phone']) ?><br>
<?= $esc(($d['shipName'] ?? '') . (!empty($d['locker']) ? ' ' . $d['locker'] : '')) ?><?= !empty($d['address']) ? ' · ' . $esc($d['address']) : '' ?><br>
<?= !empty($d['nip']) ? 'Faktura: ' . $esc($d['firm'] ?? '') . ', NIP ' . $esc($d['nip']) . '<br>' : '' ?><span class="m">Razem <?= zl((float)$o['total']) ?> · złożone <?= $esc(date('d.m.Y H:i', strtotime($o['created']))) ?></span></div>
<div class="c"><h2>Pozycje i pliki do produkcji</h2><ol>
<?php foreach ((array)($d['items'] ?? []) as $i => $it): $fs = $item_files($i); ?>
<li style="margin-bottom:12px"><b><?= $esc($it['title']) ?></b> × <?= (int)$it['qty'] ?> – <?= zl((float)$it['price']) ?><br><span class="m"><?= $esc(implode(' · ', (array)$it['lines'])) ?></span>
<?= !empty($it['text']) ? '<br>Tekst: „' . $esc($it['text']) . '”' : '' ?><?= !empty($it['notes']) ? '<br>Uwagi: ' . nl2br($esc($it['notes'])) : '' ?><br>
<?php if ($fs): foreach ($fs as $n => $_): ?><a class="f" href="<?= $esc($self . '&i=' . $i . '&f=' . rawurlencode($n)) ?>">⬇ <?= $esc($n) ?></a><?php endforeach; else: ?><span class="m"><?= $uploaded ? 'pliki klienta – w sekcji „Pliki przesłane przez klienta” niżej' : 'brak plików od klienta' ?></span><?php endif; ?></li>
<?php endforeach; ?></ol></div>
<div class="c"><h2>Pliki przesłane przez klienta (<?= count($uploaded) ?>)</h2>
<?php if ($uploaded): ?><p><a class="b" href="<?= $esc($self . '&zip=1') ?>">⬇ Pobierz wszystkie (ZIP, <?= number_format(array_sum($uploaded) / 1048576, 1, ',', ' ') ?> MB)</a></p>
<?php foreach ($uploaded as $n => $sz): ?><a class="f" href="<?= $esc($self . '&u=' . rawurlencode($n)) ?>">⬇ <?= $esc($n) ?> <span class="m"><?= number_format($sz / 1048576, 1, ',', ' ') ?> MB</span></a><?php endforeach; ?>
<?php else: ?><p class="m">Jeszcze brak. Klient dostał w mailu link „Prześlij pliki” – gdy coś wyśle, przyjdzie mail na kontakt@.</p><?php endif; ?>
<p class="m">Link dla klienta (gdyby zgubił maila): <?= $esc(rtrim((string)cfg('base_url', 'https://aiprints.pl/'), '/') . '/pliki?no=' . rawurlencode($no) . '&t=' . $o['token']) ?></p></div>
<?php if (!in_array($o['status'], ['pending', 'expired', 'failed'], true)): $sg = (string)($d['stage'] ?? 'paid'); $SG = ['paid' => 'opłacone – czeka na pracownię', 'design' => 'przygotowujemy projekt', 'proof' => 'projekt czeka na akceptację klienta', 'fix' => 'klient prosi o poprawkę', 'production' => 'w produkcji']; ?>
<div class="c"><h2>Kroki zamówienia <span class="st"><?= $esc(in_array($o['status'], ['shipped', 'ready'], true) ? $ST[$o['status']] : ($SG[$sg] ?? $sg)) ?></span></h2>
<p class="m">Klient widzi kroki w koncie (aiprints.pl/konto, logowanie kodem z maila) i w linku z maila: <a href="<?= $esc(order_url($o)) ?>" target="_blank">podgląd jak klient</a></p>
<?php foreach ((array)($d['proofs'] ?? []) as $i => $p): $dc = $p['decision'] ?? null; ?>
<div style="display:flex;gap:12px;align-items:flex-start;margin:10px 0"><a href="<?= $esc('account.php?a=img&no=' . rawurlencode($no) . '&t=' . $o['token'] . '&v=' . ($i + 1)) ?>" target="_blank"><img src="<?= $esc('account.php?a=img&no=' . rawurlencode($no) . '&t=' . $o['token'] . '&v=' . ($i + 1)) ?>" style="width:96px;height:72px;object-fit:cover;border-radius:10px;border:1px solid #e4e2de"></a>
<div><b>Wersja <?= $i + 1 ?></b> <span class="m"><?= $esc(date('d.m H:i', strtotime($p['at']))) ?></span><?= $p['note'] ? '<br><span class="m">Notatka: ' . $esc($p['note']) . '</span>' : '' ?><br>
<?= $dc ? ($dc['ok'] ? '<b style="color:#1f6b46">✓ zaakceptowany</b> ' : '<b style="color:#b3261e">✎ poprawka:</b> „' . nl2br($esc($dc['note'])) . '” ') . '<span class="m">' . $esc(date('d.m H:i', strtotime($dc['at']))) . '</span>' : '<span class="m">czeka na decyzję klienta</span>' ?></div></div>
<?php endforeach; ?>
<form method="post" action="<?= $esc($self) ?>" enctype="multipart/form-data" style="margin-top:12px;display:grid;gap:8px;background:#f7f7f6;border-radius:14px;padding:14px"><input type="hidden" name="a" value="proof">
<b><?= empty($d['proofs']) ? 'Wyślij projekt do akceptacji' : 'Wyślij nową wersję projektu' ?></b>
<input type="file" name="img" accept="image/jpeg,image/png,image/webp" required>
<input name="note" placeholder="Krótka notatka dla klienta (opcjonalnie), np. „Czcionka pisana, data pod zdjęciem”">
<button>Wyślij projekt klientowi (mail + konto)</button>
<span class="m">Obraz JPG/PNG (zrzut ekranu lub eksport z programu). Klient dostanie mail z podglądem i przyciskiem „Akceptuję / poprawka” – odpowiedź przyjdzie na kontakt@.</span></form>
<div style="display:flex;gap:8px;flex-wrap:wrap;margin-top:12px">
<form method="post" action="<?= $esc($self) ?>"><input type="hidden" name="a" value="stage"><input type="hidden" name="s" value="design"><button style="background:#fff;color:#141210;border:1px solid #d6d3ce">Przygotowujemy projekt</button></form>
<form method="post" action="<?= $esc($self) ?>"><input type="hidden" name="a" value="stage"><input type="hidden" name="s" value="production"><input type="hidden" name="mail" value="1"><button style="background:#fff;color:#141210;border:1px solid #d6d3ce">W produkcji (+ mail do klienta)</button></form></div>
<?php if (!empty($d['log'])): ?><details style="margin-top:12px"><summary class="m">Historia (<?= count($d['log']) ?>)</summary><ul class="m"><?php foreach (array_reverse($d['log']) as $l): ?><li><?= $esc(date('d.m H:i', strtotime($l['at'])) . ' – ' . $l['m']) ?></li><?php endforeach; ?></ul></details><?php endif; ?>
</div>
<?php endif; ?>
<div class="c"><h2>Adres e-mail klienta</h2>
<form method="post" action="<?= $esc($self) ?>" style="display:flex;gap:8px;flex-wrap:wrap"><input type="hidden" name="a" value="email">
<input type="email" name="email" required value="<?= $esc($o['email']) ?>" style="flex:1;min-width:220px">
<button onclick="return confirm('Zmienić adres e-mail klienta?')">Zmień adres</button></form>
<span class="m">Gdy klient poda nowy adres (stary nieaktywny). Zmiana trafia do historii; potem wyślij „Wiadomość do klienta” – pójdzie już na nowy adres.</span></div>
<div class="c"><h2>Wiadomość do klienta</h2>
<?php foreach ((array)($d['msgs'] ?? []) as $mm): ?><div style="background:#f7f7f6;border-radius:12px;padding:10px 12px;margin:0 0 8px"><span class="m"><?= $esc(date('d.m H:i', strtotime($mm['at']))) ?><?= empty($mm['sent']) ? ' · mail NIE wysłany' : ' · wysłano' ?></span><br><?= nl2br($esc($mm['text'])) ?></div><?php endforeach; ?>
<form method="post" action="<?= $esc($self) ?>" style="display:grid;gap:8px"><input type="hidden" name="a" value="msg">
<textarea name="msg" rows="5" maxlength="3000" required placeholder="Np. „Papier jest zamówiony, dotrze w 2–3 dni robocze. Na miejscu mamy też …”" style="font:15px/1.45 system-ui;padding:10px 12px;border:1px solid #d6d3ce;border-radius:12px"></textarea>
<button onclick="return confirm('Wysłać wiadomość do klienta?')">Wyślij wiadomość do klienta</button>
<span class="m">Mail z tematem „Wiadomość w sprawie zamówienia <?= $esc($no) ?>”, kopia do archiwum. Klient może odpowiedzieć – odpowiedź przyjdzie na kontakt@. Wiadomość zostaje w historii zamówienia (widzi ją też klient w koncie).</span></form></div>
<?php if ($o['status'] !== 'pending'): ?>
<div class="c"><h2>Wysyłka</h2>
<?php if (!empty($d['shipping']['tracking'])): ?><p class="m">Wysłano: <?= $esc($d['shipping']['carrier'] . ' ' . $d['shipping']['tracking']) ?> (<?= $esc(date('d.m.Y H:i', strtotime($d['shipping']['at']))) ?>). Możesz poprawić numer i wysłać mail ponownie.</p><?php endif; ?>
<form method="post" action="<?= $esc($self) ?>" style="display:flex;gap:8px;flex-wrap:wrap;align-items:center"><input type="hidden" name="a" value="ship">
<select name="carrier"><?php foreach (array_keys(CARRIERS) as $c): ?><option<?= (($d['shipping']['carrier'] ?? (str_contains((string)($d['shipName'] ?? ''), 'DPD') ? 'DPD' : 'InPost')) === $c) ? ' selected' : '' ?>><?= $esc($c) ?></option><?php endforeach; ?></select>
<input name="tracking" placeholder="Numer przesyłki" value="<?= $esc($d['shipping']['tracking'] ?? '') ?>" style="flex:1;min-width:220px">
<button>Oznacz jako wysłane i powiadom klienta</button></form>
<?php if ($pickup): ?><form method="post" action="<?= $esc($self) ?>" style="margin-top:12px"><input type="hidden" name="a" value="ready"><button>Gotowe do odbioru – powiadom klienta</button></form><?php endif; ?>
<p class="m">Numer przesyłki skopiuj z Apaczki (albo z InPost/DPD) po nadaniu paczki. Klient dostanie mail z linkiem do śledzenia.</p></div>
<?php endif; ?>
<details class="c"><summary><b>Kody rabatowe (<?= count(codes()) ?>)</b> <span class="m">– wspólne dla całego sklepu</span></summary>
<ul><?php foreach (codes() as $ck => $cp): ?><li><b><?= $esc($ck) ?></b> – <?= $esc((string)$cp) ?>%<?= isset(cfg('codes', [])[$ck]) ? ' <span class="m">(config.php)</span>' : '' ?></li><?php endforeach; ?></ul>
<form method="post" action="<?= $esc($self) ?>" style="display:flex;gap:8px;flex-wrap:wrap;align-items:center"><input type="hidden" name="a" value="code">
<input name="k" placeholder="KOD" required maxlength="40" style="text-transform:uppercase;width:160px"><input name="p" placeholder="%" inputmode="decimal" style="width:70px">
<button>Zapisz kod</button><button name="del" value="1" style="background:#a33" onclick="return confirm('Usunąć ten kod?')">Usuń</button></form>
<p class="m">Klient może wpisać kod małymi lub wielkimi literami. Kod działa bez daty ważności i limitu użyć, dopóki go nie usuniesz.</p></details>
</main></body></html>
