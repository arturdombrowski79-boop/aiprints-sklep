<?php
// Wyszukiwarka paczkomatów InPost do kasy: kod pocztowy, miasto/ulica albo położenie (lat,lng).
// Publiczne API ShipX (bez klucza). Gdy nie odpowie – klient i tak może wpisać kod ręcznie.
require __DIR__ . '/lib.php';
header('Cache-Control: no-store');
rate_limit('pkt', 60);
$q = trim(mb_substr((string)($_GET['q'] ?? ''), 0, 80)); $ll = (string)($_GET['ll'] ?? '');
$p = ['type' => 'parcel_locker', 'status' => 'Operating', 'per_page' => 8, 'fields' => 'name,address_details,location_description,distance'];
if (preg_match('/^(-?\d{1,2}\.\d+),(-?\d{1,3}\.\d+)$/', $ll, $m)) { $p['relative_point'] = $m[1] . ',' . $m[2]; $p['max_distance'] = 5000; }
elseif (preg_match('/^(\d{2})-?(\d{3})$/', $q, $m)) { $p['relative_post_code'] = $m[1] . '-' . $m[2]; $p['max_distance'] = 5000; }
elseif (preg_match('/^[A-Z]{3}\d{2,3}[A-Z]{0,3}$/i', $q)) $p['name'] = strtoupper($q);
elseif (mb_strlen($q) >= 3) { $parts = array_map('trim', explode(',', $q, 2)); $p['city'] = $parts[0]; if (!empty($parts[1])) $p['street'] = $parts[1]; }
else fail('Wpisz kod pocztowy (np. 41-500) albo miasto');
$ch = curl_init('https://api-shipx-pl.easypack24.net/v1/points?' . http_build_query($p));
curl_setopt_array($ch, [CURLOPT_RETURNTRANSFER => true, CURLOPT_TIMEOUT => 8, CURLOPT_HTTPHEADER => ['Accept: application/json']]);
$res = curl_exec($ch); $code = curl_getinfo($ch, CURLINFO_HTTP_CODE); curl_close($ch);
$j = json_decode((string)$res, true);
if (!$res || $code !== 200 || !is_array($j)) fail('Wyszukiwarka paczkomatów chwilowo nie działa – wpisz kod ręcznie', 502);
$out = [];
foreach ((array)($j['items'] ?? []) as $it) {
  $a = (array)($it['address_details'] ?? []);
  $out[] = ['name' => (string)($it['name'] ?? ''), 'addr' => trim(($a['street'] ?? '') . ' ' . ($a['building_number'] ?? '') . ', ' . ($a['post_code'] ?? '') . ' ' . ($a['city'] ?? ''), ' ,'),
    'desc' => mb_substr((string)($it['location_description'] ?? ''), 0, 80), 'km' => isset($it['distance']) ? round($it['distance'] / 1000, 1) : null];
}
out(['items' => array_values(array_filter($out, fn($x) => $x['name'] !== ''))]);
