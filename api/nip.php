<?php
// Dane firmy po NIP do faktury w kasie (przycisk „Pobierz dane firmy”).
// Źródło: Wykaz podatników VAT – „Biała Lista” Ministerstwa Finansów (wl-api.mf.gov.pl, bez klucza).
// Limit MF: ok. 100 wyszukiwań dziennie z jednego IP serwera – dlatego wynik trzymamy w pamięci podręcznej 7 dni.
// Firm spoza rejestru VAT (np. zwolnionych podmiotowo, które nigdy nie były zarejestrowane) tu nie ma – klient wpisuje dane ręcznie.
require __DIR__ . '/lib.php';
header('Cache-Control: no-store');
$nip = preg_replace('/\D/', '', (string)($_GET['nip'] ?? ''));
if (!nip_ok($nip)) fail('Sprawdź NIP – powinien mieć 10 cyfr');
rate_limit('nip', 20);
$db = db(); $db->exec('CREATE TABLE IF NOT EXISTS nip_cache (nip TEXT PRIMARY KEY, at INTEGER, data TEXT)');
$c = $db->prepare('SELECT at, data FROM nip_cache WHERE nip=?'); $c->execute([$nip]); $row = $c->fetch();
if ($row && $row['at'] > time() - 7 * 86400) out(json_decode($row['data'], true));

$url = rtrim((string)cfg('mf_api', 'https://wl-api.mf.gov.pl/'), '/') . '/api/search/nip/' . $nip . '?date=' . date('Y-m-d'); // mf_api – tylko do testów lokalnych
$ch = curl_init($url);
curl_setopt_array($ch, [CURLOPT_RETURNTRANSFER => true, CURLOPT_TIMEOUT => 8, CURLOPT_HTTPHEADER => ['Accept: application/json']]);
$res = curl_exec($ch); $code = curl_getinfo($ch, CURLINFO_HTTP_CODE); curl_close($ch);
$j = json_decode((string)$res, true);
if (!$res || !is_array($j) || ($code !== 200 && $code !== 400)) fail('Rejestr firm chwilowo nie odpowiada – wpisz dane ręcznie', 502);
$s = $j['result']['subject'] ?? null;
if (!$s) fail('Nie znaleźliśmy tego NIP w wykazie podatników VAT – wpisz dane firmy ręcznie', 404);
$addr = (string)(($s['workingAddress'] ?? '') ?: ($s['residenceAddress'] ?? ''));
$out = array_merge(['nip' => $nip, 'name' => trim((string)$s['name']), 'vat' => (string)($s['statusVat'] ?? '')], nip_addr($addr));
$db->prepare('INSERT OR REPLACE INTO nip_cache (nip, at, data) VALUES (?,?,?)')->execute([$nip, time(), json_encode($out, JSON_UNESCAPED_UNICODE)]);
out($out);
