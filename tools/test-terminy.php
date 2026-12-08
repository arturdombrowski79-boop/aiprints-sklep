<?php
// Pomocnik dla tools/test-terminy.mjs: liczy terminy serwerem (api/terminy.php – to, co trafia do maila z potwierdzeniem).
// Wejście (stdin): {"T": {break, xmas, dni}, "cases": [[kind, dzień], …]} → wyjście: [{od, do, podglad, przed, tekst}, …]
require __DIR__ . '/../api/terminy.php';
$in = json_decode((string)stream_get_contents(STDIN), true);
$out = [];
foreach ($in['cases'] as [$k, $t]) { $r = t_termin($k, $t, $in['T']); $out[] = ['od' => $r['od'], 'do' => $r['do'], 'podglad' => $r['podglad'], 'przed' => $r['przed'], 'tekst' => t_tekst($r)]; }
echo json_encode($out, JSON_UNESCAPED_UNICODE);
