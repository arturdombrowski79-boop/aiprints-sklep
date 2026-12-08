<?php
// Terminy wysyłki po stronie serwera – ta sama logika co src/scripts/terminy.js (karta produktu i kasa).
// Ustawienia (przerwa, święta, dni robocze) przychodzą z api/catalog.json → "terminy" (tools/api_catalog.mjs z src/data/config.js),
// więc mail i karta produktu zawsze liczą z tych samych danych. Zgodność pilnuje tools/test-terminy.mjs (wywołuje tools/test-terminy.php).
declare(strict_types=1);

function t_cfg(): array {
  static $t = null; if ($t !== null) return $t;
  $c = function_exists('catalog') ? catalog() : [];
  return $t = $c['terminy'] ?? ['break' => [], 'xmas' => [], 'dni' => ['ready' => [1, 3], 'files' => [2, 7], 'gift' => [7, 12], 'video' => [1, 5]]];
}
function t_dzis(): string { return (new DateTime('now', new DateTimeZone('Europe/Warsaw')))->format('Y-m-d'); }
function t_przerwa(string $iso, array $B): bool { return !empty($B['from']) && $iso >= $B['from'] && $iso <= $B['to']; }
// n dni roboczych po dacie (bez weekendów i dni przerwy)
function t_robocze(string $iso, int $n, array $B): string {
  $d = new DateTime($iso . ' 12:00:00', new DateTimeZone('UTC'));
  while ($n > 0) { $d->modify('+1 day'); $s = $d->format('Y-m-d'); if ((int)$d->format('N') < 6 && !t_przerwa($s, $B)) $n--; }
  return $d->format('Y-m-d');
}
function t_przed(array $B): string { // ostatni dzień roboczy przed przerwą
  $d = new DateTime($B['from'] . ' 12:00:00', new DateTimeZone('UTC'));
  do $d->modify('-1 day'); while ((int)$d->format('N') >= 6);
  return $d->format('Y-m-d');
}
function t_fmt(string $iso): string {
  static $m = ['', 'stycznia', 'lutego', 'marca', 'kwietnia', 'maja', 'czerwca', 'lipca', 'sierpnia', 'września', 'października', 'listopada', 'grudnia'];
  [, $mm, $dd] = explode('-', $iso); return (int)$dd . ' ' . $m[(int)$mm];
}
// jak termin() w terminy.js: od, do, podglad, przed (personalizowane do XMAS.pers), xmas, przerwa
function t_termin(string $kind, string $today, ?array $T = null): array {
  $T ??= t_cfg(); $B = (array)($T['break'] ?? []); $X = (array)($T['xmas'] ?? []); $D = (array)$T['dni'];
  [$a, $b] = $D[$kind] ?? $D['gift']; $od = t_robocze($today, (int)$a, $B); $do = t_robocze($today, (int)$b, $B);
  if ($kind === 'ready' && !empty($X['to']) && $today <= $X['to'] && !empty($B['from']) && $do >= $B['from']) { $do = t_przed($B); if ($od > $do) $od = $do; }
  $przed = false;
  if ($kind !== 'ready' && !empty($X['pers']) && $today <= $X['pers'] && !empty($B['from']) && $do >= $B['from']) { $do = t_przed($B); if ($od > $do) $od = $do; $przed = true; }
  $podglad = (isset($D[$kind]) && $kind !== 'gift') ? null : t_robocze($today, 2, $B);
  return ['od' => $od, 'do' => $do, 'podglad' => $podglad, 'przed' => $przed, 'xmas' => $kind === 'ready' && !empty($X['to']) && $today <= $X['to'],
    'przerwa' => !empty($B['from']) && $today <= $B['to'] && $do >= $B['from'], 'kind' => $kind];
}
// tekst terminu jak na karcie produktu: „ok. 10 grudnia–17 grudnia” / „do 18 grudnia”
function t_tekst(array $r): string {
  if ($r['przed']) return 'do ' . t_fmt($r['do']);
  return 'ok. ' . ($r['od'] === $r['do'] ? t_fmt($r['od']) : t_fmt($r['od']) . '–' . t_fmt($r['do']));
}
// rodzaj pozycji zamówienia tak jak na karcie produktu (data-kind: digital → video, inaczej kind z katalogu)
function t_kind(array $it): string {
  $p = (function_exists('catalog') ? catalog() : [])['products'][$it['slug'] ?? ''] ?? [];
  if (!empty($p['dig'])) return 'video';
  $k = (string)($it['kind'] ?? ($p['kind'] ?? 'gift'));
  return isset(t_cfg()['dni'][$k]) ? $k : 'gift';
}
// termin całego zamówienia = pozycja, która wyjedzie najpóźniej
function t_zamowienie(array $items, ?string $today = null): array {
  $today ??= t_dzis(); $best = null;
  foreach ($items as $it) { $r = t_termin(t_kind($it), $today); if (!$best || $r['do'] > $best['do'] || ($r['do'] === $best['do'] && $r['od'] > $best['od'])) $best = $r; }
  $best ??= t_termin('gift', $today);
  $best['tekst'] = t_tekst($best);
  $B = (array)(t_cfg()['break'] ?? []);
  $best['uwaga'] = $best['przerwa'] ? ' Termin uwzględnia przerwę w pracowni ' . date('j.m', strtotime($B['from'])) . '–' . date('j.m', strtotime($B['to'])) . '.' : '';
  return $best;
}
