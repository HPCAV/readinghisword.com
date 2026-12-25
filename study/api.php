<?php
/* ReadingHisWord.com: fetch one chapter (OT or NT) of a licensed translation (NIV, NASB, CSB, NKJV, NLT, NASB 2020, CEV, GNT and the licensed Spanish and Portuguese texts via API.Bible; ESV via Crossway).
   API keys live outside the web root in /home/readqrbm/rhw-keys.php and never reach the browser.
   Returns {"verses": {"16": "For God so loved..."}, "fums": "..."}.
   Nothing is stored on the server (publisher terms limit caching). Public domain (CC0). */
header('Content-Type: application/json; charset=utf-8');
header('Cache-Control: private, max-age=3600');
header('X-Robots-Tag: noindex');

// The keys live outside the web root, at an absolute path (the site is now served from readinghisword.com/study/).
$keys = @include '/home/readqrbm/rhw-keys.php';
if (!is_array($keys)) { http_response_code(500); echo '{"error":"not configured"}'; exit; }

$t = $_GET['t'] ?? '';
$b = $_GET['b'] ?? '';
$c = (int)($_GET['c'] ?? 0);
$v = (int)($_GET['v'] ?? 0);   // optional: one verse only (verse mode); 0 = the whole chapter
$v2 = (int)($_GET['v2'] ?? 0); // optional: last verse of a range in the same chapter (range mode)

$USFM = ['Gen'=>'GEN','Exo'=>'EXO','Lev'=>'LEV','Num'=>'NUM','Deu'=>'DEU','Jos'=>'JOS','Jdg'=>'JDG','Rut'=>'RUT','1Sa'=>'1SA','2Sa'=>'2SA','1Ki'=>'1KI','2Ki'=>'2KI','1Ch'=>'1CH','2Ch'=>'2CH','Ezr'=>'EZR','Neh'=>'NEH','Est'=>'EST','Job'=>'JOB','Psa'=>'PSA','Pro'=>'PRO','Ecc'=>'ECC','Sng'=>'SNG','Isa'=>'ISA','Jer'=>'JER','Lam'=>'LAM','Ezk'=>'EZK','Dan'=>'DAN','Hos'=>'HOS','Jol'=>'JOL','Amo'=>'AMO','Oba'=>'OBA','Jon'=>'JON','Mic'=>'MIC','Nam'=>'NAM','Hab'=>'HAB','Zep'=>'ZEP','Hag'=>'HAG','Zec'=>'ZEC','Mal'=>'MAL',
  'Mat'=>'MAT','Mrk'=>'MRK','Luk'=>'LUK','Jhn'=>'JHN','Act'=>'ACT','Rom'=>'ROM','1Co'=>'1CO','2Co'=>'2CO',
  'Gal'=>'GAL','Eph'=>'EPH','Php'=>'PHP','Col'=>'COL','1Th'=>'1TH','2Th'=>'2TH','1Ti'=>'1TI','2Ti'=>'2TI','Tit'=>'TIT',
  'Phm'=>'PHM','Heb'=>'HEB','Jas'=>'JAS','1Pe'=>'1PE','2Pe'=>'2PE','1Jn'=>'1JN','2Jn'=>'2JN','3Jn'=>'3JN','Jud'=>'JUD','Rev'=>'REV'];
$ESVNAME = ['Gen'=>'Genesis','Exo'=>'Exodus','Lev'=>'Leviticus','Num'=>'Numbers','Deu'=>'Deuteronomy','Jos'=>'Joshua','Jdg'=>'Judges','Rut'=>'Ruth','1Sa'=>'1 Samuel','2Sa'=>'2 Samuel','1Ki'=>'1 Kings','2Ki'=>'2 Kings','1Ch'=>'1 Chronicles','2Ch'=>'2 Chronicles','Ezr'=>'Ezra','Neh'=>'Nehemiah','Est'=>'Esther','Job'=>'Job','Psa'=>'Psalm','Pro'=>'Proverbs','Ecc'=>'Ecclesiastes','Sng'=>'Song of Solomon','Isa'=>'Isaiah','Jer'=>'Jeremiah','Lam'=>'Lamentations','Ezk'=>'Ezekiel','Dan'=>'Daniel','Hos'=>'Hosea','Jol'=>'Joel','Amo'=>'Amos','Oba'=>'Obadiah','Jon'=>'Jonah','Mic'=>'Micah','Nam'=>'Nahum','Hab'=>'Habakkuk','Zep'=>'Zephaniah','Hag'=>'Haggai','Zec'=>'Zechariah','Mal'=>'Malachi',
  'Mat'=>'Matthew','Mrk'=>'Mark','Luk'=>'Luke','Jhn'=>'John','Act'=>'Acts','Rom'=>'Romans','1Co'=>'1 Corinthians',
  '2Co'=>'2 Corinthians','Gal'=>'Galatians','Eph'=>'Ephesians','Php'=>'Philippians','Col'=>'Colossians','1Th'=>'1 Thessalonians',
  '2Th'=>'2 Thessalonians','1Ti'=>'1 Timothy','2Ti'=>'2 Timothy','Tit'=>'Titus','Phm'=>'Philemon','Heb'=>'Hebrews',
  'Jas'=>'James','1Pe'=>'1 Peter','2Pe'=>'2 Peter','1Jn'=>'1 John','2Jn'=>'2 John','3Jn'=>'3 John','Jud'=>'Jude','Rev'=>'Revelation'];
$BIBLE = ['NIV'=>'78a9f6124f344018-01', 'NASB'=>'b8ee27bcd1cae43a-01', 'CSB'=>'a556c5305ee15c3f-01',
  'NKJV'=>'63097d2a0a2f7db3-01', 'NLT'=>'d6e14a625393b4da-01', 'NASB20'=>'a761ca71e0b3ddcf-01', 'CEV'=>'555fef9a6cb31151-01', 'GNT'=>'61fd76eafa1577c2-02',
  'RVR1995'=>'c73329e85f47a957-01',
  // Licensed on the site's API.Bible plan (Dick, Dec 17, 2026): Spanish
  'LBLA'=>'e3f420b9665abaeb-01',
  'NBLA'=>'ce11b813f9a27e20-01',
  'NTV'=>'826f63861180e056-01',
  'DHH'=>'e607eb87e0ad749c-01',
  // and Portuguese (Dios habla hoy is the 4th edition's Estándar text, not the deuterocanonical one)
  'ARA'=>'afc24de218ef6e38-01',
  'ARC'=>'3129f41d6c0103b0-01',
  'RC69'=>'a45adb20f641ce8d-01',
  'NAA'=>'1368c5774fbd64c0-01',
  'NTLH'=>'acef2bc597c450a1-01',
  'TB'=>'75a75f8742d7f40f-01',
  'NVT'=>'41a6caa722a21d88-01',
  'RVR1909'=>'592420522e16049f-01',
  'JND'=>'a93a92589195411f-01',
  'LUT1912'=>'926aa5efbc5e04e2-01',
  'ELB1905'=>'95410db44ef800c1-01',
  'OCCB'=>'7ea794434e9ea7ee-01',
  'OCCBT'=>'a6e06d2c5b90ad89-01',
  'BLT'=>'d63894c8d9a7a503-01',
  'DB1885'=>'41f25b97f468e10b-01',
  'PCV1939'=>'ead7b4cc5007389c-01',
  'UBG'=>'1c9761e0230da6e0-01',
  'ONPU'=>'6c696cd1d82e2723-03',
  'VI1934'=>'1b878de073afef07-01',
  'OVCB'=>'5cc7093967a0a392-01',
  'ONEN'=>'611f8eb23aec8f13-01',
  'BSA'=>'496cafdffc23197b-01',
  'IRV'=>'1e8ab327edbce67f-01',
  'HCV'=>'2133003bb8b5e62b-01',
  'ONAV'=>'b17e246951402e50-01'];

$LOCAL = ['SV' => 'sv', 'ALM1911' => 'alm', 'KP1905' => 'kp', 'LSG' => 'lsg', 'OST' => 'ost', 'PGR' => 'pgr', 'SBL' => 'sbl', 'CUVS' => 'cuvs', 'CUVT' => 'cuvt', 'WCB' => 'wcb', 'RIV' => 'riv', 'OGI' => 'ogi', 'UFB' => 'ufb', 'TKW' => 'tkw', 'OV' => 'ov', 'BPM' => 'bpm', 'BES' => 'bes', 'BLM' => 'blm', 'BLL' => 'bll', 'BIBLA' => 'bibla', 'AVD' => 'avd', 'TAIRV' => 'tairv', 'TEIRV' => 'teirv', 'KRV' => 'krv', 'OAB' => 'oab', 'OYCB' => 'oycb', 'ASD' => 'asd', 'ADB' => 'adb', 'SYN' => 'syn', 'FB' => 'rusfb', 'ONBV' => 'spaonbv', 'PDDPT' => 'pddpt', 'ONBVP' => 'poronbv', 'OTCV' => 'otcv', 'OTSA' => 'otsa', 'OPLNT' => 'oplnt', 'FEB' => 'feb', 'UMK' => 'umk', 'UMKL' => 'umkl'];
// The Biblica Ukrainian translation numbers the Psalms the Orthodox (Septuagint) way, so its Psalm 23 is our 24: New Testament only.
if ($t === 'ONPU' && $b === 'Psa') { http_response_code(404); echo '{"error":"not in this translation"}'; exit; }

if (!isset($USFM[$b]) || $c < 1 || $c > 150 || $v < 0 || $v > 176 || $v2 < 0 || $v2 > 176 || ($v2 && $v2 < $v) || !($t === 'ESV' || isset($LOCAL[$t]) || isset($BIBLE[$t]))) {
  http_response_code(400); echo '{"error":"bad request"}'; exit;
}

function fetch_json($url, $headers) {
  $ch = curl_init($url);
  curl_setopt_array($ch, [CURLOPT_RETURNTRANSFER => true, CURLOPT_TIMEOUT => 20, CURLOPT_HTTPHEADER => $headers]);
  $body = curl_exec($ch);
  $code = curl_getinfo($ch, CURLINFO_HTTP_CODE);
  curl_close($ch);
  if ($code !== 200 || !$body) return null;
  return json_decode($body, true);
}
function split_verses($text) {
  $out = [];
  $parts = preg_split('/\[(\d+)\]/', $text, -1, PREG_SPLIT_DELIM_CAPTURE);
  for ($i = 1; $i + 1 < count($parts); $i += 2) {
    $v = trim(preg_replace('/\s+/u', ' ', $parts[$i + 1]));
    if ($v !== '') $out[(string)(int)$parts[$i]] = $v;
  }
  return $out;
}

// Public-domain Bibles stored on this server as study/<dir>/<book>.json (no outside call):
// Statenvertaling (Dutch), Almeida 1911 (Portuguese)
if (isset($LOCAL[$t])) {
  $all = json_decode(@file_get_contents(__DIR__ . '/' . $LOCAL[$t] . '/' . $b . '.json'), true);
  $ch = $all[(string)$c] ?? null;
  if (!$ch) { http_response_code(404); echo '{"error":"not found"}'; exit; }
  if ($v) { $out = []; foreach ($ch as $n => $txt) { if ((int)$n >= $v && (int)$n <= max($v, $v2)) $out[$n] = $txt; } $ch = $out; }
  header('Cache-Control: public, max-age=86400');
  echo json_encode(['verses' => $ch], JSON_UNESCAPED_UNICODE);
  exit;
}

if ($t === 'ESV') {
  $q = http_build_query(['q' => $ESVNAME[$b] . ' ' . $c . ($v ? ':' . $v . ($v2 > $v ? '-' . $v2 : '') : ''), 'include-passage-references' => 'false',
    'include-verse-numbers' => 'true', 'include-first-verse-numbers' => 'true', 'include-footnotes' => 'false',
    'include-footnote-body' => 'false', 'include-headings' => 'false', 'include-short-copyright' => 'false',
    'include-selahs' => 'true', 'indent-paragraphs' => '0', 'indent-poetry' => 'false']);
  $d = fetch_json('https://api.esv.org/v3/passage/text/?' . $q, ['Authorization: Token ' . $keys['esv']]);
  if (!$d || empty($d['passages'])) { http_response_code(502); echo '{"error":"upstream"}'; exit; }
  echo json_encode(['verses' => split_verses(implode("\n", $d['passages']))], JSON_UNESCAPED_UNICODE);
  exit;
}

$q = http_build_query(['content-type' => 'text', 'include-notes' => 'false', 'include-titles' => 'false',
  'include-chapter-numbers' => 'false', 'include-verse-numbers' => 'true', 'include-verse-spans' => 'false']);
$d = fetch_json('https://rest.api.bible/v1/bibles/' . $BIBLE[$t] . ($v ? '/passages/' . $USFM[$b] . '.' . $c . '.' . $v . ($v2 > $v ? '-' . $USFM[$b] . '.' . $c . '.' . $v2 : '') : '/chapters/' . $USFM[$b] . '.' . $c) . '?' . $q,
  ['api-key: ' . $keys['apibible']]);
if (!$d || empty($d['data']['content'])) { http_response_code(502); echo '{"error":"upstream"}'; exit; }
// The Vietnamese 1934 text on API.Bible has old VNI conversion errors on capitals with tone marks ("Aùnh" = "Ánh").
if ($t === 'VI1934') { $VNI = ["Aù" => "Á", "Aø" => "À", "Aû" => "Ả", "Aõ" => "Ã", "Aï" => "Ạ", "Eù" => "É", "Eø" => "È", "Eû" => "Ẻ", "Eõ" => "Ẽ", "Eï" => "Ẹ", "Iù" => "Í", "Iø" => "Ì", "Iû" => "Ỉ", "Iõ" => "Ĩ", "Iï" => "Ị", "Où" => "Ó", "Oø" => "Ò", "Oû" => "Ỏ", "Oõ" => "Õ", "Oï" => "Ọ", "Uù" => "Ú", "Uø" => "Ù", "Uû" => "Ủ", "Uõ" => "Ũ", "Uï" => "Ụ", "Yù" => "Ý", "Yø" => "Ỳ", "Yû" => "Ỷ", "Yõ" => "Ỹ", "Yï" => "Ỵ", "Âù" => "Ấ", "Âø" => "Ầ", "Âû" => "Ẩ", "Âõ" => "Ẫ", "Âï" => "Ậ", "Êù" => "Ế", "Êø" => "Ề", "Êû" => "Ể", "Êõ" => "Ễ", "Êï" => "Ệ", "Ôù" => "Ố", "Ôø" => "Ồ", "Ôû" => "Ổ", "Ôõ" => "Ỗ", "Ôï" => "Ộ", "Ăù" => "Ắ", "Ăø" => "Ằ", "Ăû" => "Ẳ", "Ăõ" => "Ẵ", "Ăï" => "Ặ", "Ơù" => "Ớ", "Ơø" => "Ờ", "Ơû" => "Ở", "Ơõ" => "Ỡ", "Ơï" => "Ợ", "Ưù" => "Ứ", "Ưø" => "Ừ", "Ưû" => "Ử", "Ưõ" => "Ữ", "Ưï" => "Ự"]; $d['data']['content'] = strtr($d['data']['content'], $VNI); }
echo json_encode(['verses' => split_verses($d['data']['content']), 'fums' => $d['meta']['fumsToken'] ?? null],
  JSON_UNESCAPED_UNICODE);
