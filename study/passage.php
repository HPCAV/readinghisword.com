<?php
/* ReadingHisWord.com: the text of a verse or short range in one public-domain Bible, for the reference pop-ups.
   GET passage.php?t=<version folder>&b=<book id>&c=<chapter>&v=<verse>[&c2=<end chapter>&v2=<end verse>]
   Reads <version folder>/<book id>.json (the plain per-book files, {chapter: {verse: text}}) and returns
     { verses: [ { c, v, t } ... ], more: true if the range was cut short }
   v=0 means the whole chapter. At most 40 verses are returned.
   Only the plain public-domain and open-licence files are read; licensed translations never pass through here.
   Public domain (CC0). */
header('Content-Type: application/json; charset=utf-8');
header('X-Content-Type-Options: nosniff');

function fail($code, $msg) { http_response_code($code); header('Cache-Control: no-store'); echo json_encode(['error' => $msg]); exit; }
function intParam($name, $default) {
  if (!isset($_GET[$name]) || $_GET[$name] === '') return $default;
  $x = $_GET[$name];
  if (!is_string($x) || !ctype_digit($x) || strlen($x) > 3) fail(400, 'bad reference');
  return (int)$x;
}

$t = $_GET['t'] ?? '';
if (!is_string($t) || !preg_match('/^[a-z0-9]{2,12}$/', $t)) fail(400, 'bad version');
$b = $_GET['b'] ?? '';
if (!is_string($b) || !preg_match('/^[1-3]?[A-Z][a-z]{1,2}$/', $b)) fail(400, 'bad book');
$file = __DIR__ . '/' . $t . '/' . $b . '.json';
if (!is_file($file)) fail(404, 'not found');

$c1 = intParam('c', 0); $v1 = intParam('v', 0);
$c2 = intParam('c2', $c1); $v2 = intParam('v2', $v1);
if ($c1 < 1 || $c2 < $c1) fail(400, 'bad reference');
if ($c2 > $c1 + 2) $c2 = $c1 + 2;

$book = json_decode(file_get_contents($file), true);
if (!is_array($book)) fail(500, 'unreadable');

$out = []; $more = false;
for ($c = $c1; $c <= $c2; $c++) {
  $ch = $book[(string)$c] ?? null;
  if (!is_array($ch)) continue;
  $nums = array_map('intval', array_keys($ch));
  sort($nums);
  foreach ($nums as $v) {
    if ($v1 && $c === $c1 && $v < $v1) continue;
    if ($v2 && $c === $c2 && $v > $v2) break;
    if (count($out) >= 40) { $more = true; break 2; }
    $out[] = ['c' => $c, 'v' => $v, 't' => $ch[(string)$v]];
  }
}
if (!$out) fail(404, 'no such verses');
header('Cache-Control: public, max-age=604800');
echo json_encode(['verses' => $out, 'more' => $more], JSON_UNESCAPED_UNICODE);
