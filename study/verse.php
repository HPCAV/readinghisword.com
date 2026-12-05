<?php
/* ReadingHisWord.com: one verse or a short range of the study data, for verse and range modes.
   GET verse.php?b=<book slug>&c=<chapter>&v=<verse>[&c2=<end chapter>&v2=<end verse>]
   Reads data/<slug>/<c>.json on the server and returns only what those modes show:
     { lang, verseOnly: true,
       range:  { c1, v1, c2, v2 }   the range actually returned (clamped to real verses; v=999 means "the last verse")
       verses: [ verse objects, each with its chapter "c": texts, words, xref, comm, commRange ]
       vlist, vlist2: every verse number in the first and last chapters (verse stepping)
       comms:  [ commentaries with something on these verses ]
       notes:  { <commentary id>: [ { c, v, range, html, covers, intro, preceding } ] }
               the notes inside the range, preceded (when the first verse has no note of its own)
               by the nearest earlier note in the chapter, or else the chapter introduction }
   A range may cover up to three chapters and 200 verses.
   Only public-domain study data passes through here. Licensed translations stay in api.php and are never stored.
   Public domain (CC0). */
header('Content-Type: application/json; charset=utf-8');
header('X-Content-Type-Options: nosniff');
header('Access-Control-Allow-Origin: *');

function fail($code, $msg) { http_response_code($code); header('Cache-Control: no-store'); echo json_encode(['error' => $msg]); exit; }
function intParam($name, $default) {
  if (!isset($_GET[$name]) || $_GET[$name] === '') return $default;
  $x = $_GET[$name];
  if (!is_string($x) || !ctype_digit($x) || strlen($x) > 4) fail(400, 'bad reference');
  return (int)$x;
}

$b = $_GET['b'] ?? '';
if (!is_string($b) || strlen($b) > 32 || !preg_match('/^[a-z0-9]+(?:-[a-z0-9]+)*$/', $b)) fail(400, 'bad book');
$c1 = intParam('c', 0); $v1 = intParam('v', 0);
$c2 = intParam('c2', $c1); $v2 = intParam('v2', $v1);
if ($c1 < 1 || $c1 > 150 || $v1 < 1 || $v1 > 999 || $c2 < $c1 || $c2 > $c1 + 2 || $v2 < 1 || $v2 > 999 || ($c2 === $c1 && $v2 < $v1)) fail(400, 'bad reference');

// Whitelist: the book must be listed in data/meta.json, and the chapters must exist in it.
$meta = json_decode(@file_get_contents(__DIR__ . '/data/meta.json'), true);
$book = null;
foreach (($meta['books'] ?? []) as $bk) if (($bk['slug'] ?? '') === $b) { $book = $bk; break; }
if (!$book || $c1 > (int)$book['chapters']) fail(404, 'not found');
$c2 = min($c2, (int)$book['chapters']);
$files = [];
for ($c = $c1; $c <= $c2; $c++) {
  $f = __DIR__ . '/data/' . $b . '/' . $c . '.json';
  if (!is_file($f)) fail(404, 'not found');
  $files[$c] = $f;
}

// Conditional requests: the answer only changes when a chapter file does.
$sig = '';
foreach ($files as $f) $sig .= filemtime($f) . ':' . filesize($f) . ';';
$etag = '"' . substr(sha1($sig . "$c1.$v1-$c2.$v2"), 0, 20) . '"';
$mtime = max(array_map('filemtime', $files));
header('Cache-Control: public, max-age=3600');
header('ETag: ' . $etag);
header('Last-Modified: ' . gmdate('D, d M Y H:i:s', $mtime) . ' GMT');
if (trim($_SERVER['HTTP_IF_NONE_MATCH'] ?? '') === $etag) { http_response_code(304); exit; }

$ch = [];
foreach ($files as $c => $f) {
  $d = json_decode(file_get_contents($f), true);
  if (!is_array($d) || empty($d['verses'])) fail(404, 'not found');
  $ch[$c] = $d;
}
$nums = function ($d) { return array_map(function ($x) { return (int)$x['v']; }, $d['verses']); };
$vlist = $nums($ch[$c1]); $vlist2 = $nums($ch[$c2]);
// clamp to real verses: past the end -> last verse; a missing verse -> the next one
$clamp = function ($v, $list) { if ($v > end($list)) return end($list); foreach ($list as $n) if ($n >= $v) return $n; return end($list); };
$v1 = $clamp($v1, $vlist);
$v2 = $clamp($v2, $vlist2);
if ($c2 === $c1 && $v2 < $v1) $v2 = $v1;
$start = $c1 * 1000 + $v1; $end = $c2 * 1000 + $v2;

$verses = [];
foreach ($ch as $c => $d) foreach ($d['verses'] as $x) {
  $k = $c * 1000 + (int)$x['v'];
  if ($k >= $start && $k <= $end) { $x['c'] = $c; $verses[] = $x; }
  if (count($verses) >= 200) break 2;
}
$last = end($verses); $c2 = $last['c']; $v2 = (int)$last['v'];

// Notes for each commentary
$ids = [];
foreach ($ch as $d) {
  foreach (array_keys($d['intro'] ?? []) as $k) if (!in_array($k, $ids, true)) $ids[] = $k;
  foreach ($d['verses'] as $x) foreach (array_keys($x['comm'] ?? []) as $k) if (!in_array($k, $ids, true)) $ids[] = $k;
}
$notes = [];
$d1 = $ch[$c1];
foreach ($ids as $cid) {
  $list = [];
  $first = $verses[0];
  if (empty($first['comm'][$cid])) {           // the note in force at the first verse
    $hit = null;
    foreach ($d1['verses'] as $x) { if ((int)$x['v'] > $v1) break; if (!empty($x['comm'][$cid])) $hit = $x; }
    if ($hit) {
      $range = $hit['commRange'][$cid] ?? null;
      $covers = false;
      if ($range && preg_match('/(\d+):(\d+)(?:\s*[-–]\s*(?:(\d+):)?(\d+))?/u', $range, $m)) {
        $endC = !empty($m[3]) ? (int)$m[3] : (int)$m[1];
        $endV = isset($m[4]) && $m[4] !== '' ? (int)$m[4] : (int)$m[2];
        $covers = $endC > $c1 || ($endC === $c1 && $endV >= $v1);
      }
      $list[] = ['c' => $c1, 'v' => (int)$hit['v'], 'range' => $range ?: ($c1 . ':' . $hit['v']), 'html' => $hit['comm'][$cid], 'covers' => $covers, 'preceding' => true];
    } elseif (!empty($d1['intro'][$cid])) {
      $list[] = ['c' => $c1, 'v' => 0, 'html' => $d1['intro'][$cid], 'covers' => true, 'intro' => true];
    }
  }
  foreach ($verses as $x) if (!empty($x['comm'][$cid])) {
    $list[] = ['c' => $x['c'], 'v' => (int)$x['v'], 'range' => $x['commRange'][$cid] ?? ($x['c'] . ':' . $x['v']), 'html' => $x['comm'][$cid], 'covers' => true];
  }
  if ($list) $notes[$cid] = $list;
}

echo json_encode([
  'chapter' => $c1,
  'lang' => $d1['lang'] ?? null,
  'verseOnly' => true,
  'range' => ['c1' => $c1, 'v1' => $v1, 'c2' => $c2, 'v2' => $v2],
  'verses' => $verses,
  'vlist' => $vlist,
  'vlist2' => $vlist2,
  'comms' => array_keys($notes),
  'notes' => (object)$notes,
], JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES);
