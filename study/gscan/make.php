<?php
// Cuts one text column out of a Gesenius page scan (archive.org), levels and scales it, saves it here as n<leaf><L|R>.webp
// and serves it. .htaccess sends requests for a missing n*.webp to this script, so each column is made only once.
// Column boxes and grey levels: ../data/gesenius-cols.json (scripts/gesenius_cols.py).
$n = $_GET['n'] ?? '';
if (!preg_match('/^n(\d{2,3})([LR])$/', $n, $m)) { http_response_code(404); exit; }
$leaf = (int)$m[1]; $col = $m[2];
$cols = json_decode(file_get_contents(__DIR__ . '/../data/gesenius-cols.json'), true);
if (!isset($cols[(string)$leaf])) { http_response_code(404); exit; }
$c = $cols[(string)$leaf];
$out = __DIR__ . "/n{$leaf}{$col}.webp";
$lock = fopen(__DIR__ . "/.lock-{$leaf}", 'c'); flock($lock, LOCK_EX);
if (!is_file($out)) {
    $ch = curl_init("https://archive.org/download/hebrewchaldeelex00geseuoft/page/n{$leaf}.jpg");
    curl_setopt_array($ch, [CURLOPT_RETURNTRANSFER => true, CURLOPT_FOLLOWLOCATION => true, CURLOPT_TIMEOUT => 60]);
    $jpg = curl_exec($ch);
    if (curl_getinfo($ch, CURLINFO_HTTP_CODE) != 200 || !$jpg) { http_response_code(502); exit; }
    $im = imagecreatefromstring($jpg); unset($jpg);
    if (!$im) { http_response_code(502); exit; }
    foreach (['L', 'R'] as $k) {            // make both columns from one download
        [$x0, $y0, $x1, $y1] = $c[$k]; [$lo, $hi] = $c['lv'][$k];
        $w = $x1 - $x0; $h = $y1 - $y0;
        $cr = imagecreatetruecolor($w, $h); imagecopy($cr, $im, 0, 0, $x0, $y0, $w, $h);
        imagefilter($cr, IMG_FILTER_GRAYSCALE);
        $ow = 720; $oh = (int)round($h * $ow / $w);
        $sc = imagescale($cr, $ow, $oh, IMG_BICUBIC); imagedestroy($cr);
        // levels: map lo..hi to 0..255 through a 256-entry grey palette
        imagetruecolortopalette($sc, false, 256);
        for ($i = 0, $nc = imagecolorstotal($sc); $i < $nc; $i++) {
            $g = imagecolorsforindex($sc, $i)['red'];
            $v = max(0, min(255, (int)round(($g - $lo) * 255 / max(1, $hi - $lo))));
            imagecolorset($sc, $i, $v, $v, $v);
        }
        imagepalettetotruecolor($sc);
        imagewebp($sc, __DIR__ . "/n{$leaf}{$k}.webp.tmp", 40);
        rename(__DIR__ . "/n{$leaf}{$k}.webp.tmp", __DIR__ . "/n{$leaf}{$k}.webp");
        imagedestroy($sc);
    }
    imagedestroy($im);
}
flock($lock, LOCK_UN); fclose($lock); @unlink(__DIR__ . "/.lock-{$leaf}");
header('Content-Type: image/webp');
header('Cache-Control: public, max-age=31536000, immutable');
readfile($out);
