<?php
/*
 * The Android app's content feed, part 2 of 2: the server's cron job (see docs/app-feed.md).
 *
 * Reads the files already on the server (the Study Tools under /study/ and the lesson files the site build
 * uploads to /app/v1/), groups them into packs, and writes:
 *   /app/v1/packs/<id>.json                 each pack's file list: path, bytes and SHA-256 of every file
 *   /app/v1/bundles/<id>-<version>.zip      the whole pack in one download, in the .rhwpack layout
 *   /app/v1/manifest.json                   the list of packs, written last
 * Nothing is copied: a pack's files are downloaded from their existing URLs (base + p).
 *
 * Run it from cron every hour at :45 (after the site build at :23) and by hand when needed:
 *   php /home/readqrbm/public_html/app/v1/make-manifest.php
 * Options:
 *   --root=DIR      the docroot (default: two folders up from this script, i.e. public_html)
 *   --state=DIR     where the hash cache and lock live, outside the docroot (default: <root>/../rhw-app-state)
 *   --no-bundles    skip building zip bundles (the manifest then lists none)
 *   --dry-run       hash and report, write nothing
 *   --report        print every pack's size
 *   --quiet         print only problems
 *
 * It is cheap when nothing changed: a file is hashed again only when its size or modified time changes, and a
 * file the job writes is rewritten only when its content changes (so the ETag stays the same).
 * Plain PHP 7.4+ (ZipArchive for the bundles). Public domain (CC0).
 */

if (PHP_SAPI !== 'cli') { http_response_code(404); exit; }

const FEED_FORMAT = 1;
const MIN_APP_VERSION = 1;
const BUNDLE_GRACE = 172800;           // a superseded bundle stays this long (seconds) for downloads in progress
const RETIRED_KEEP = 31536000;         // a pack that disappears stays in the manifest, marked retired, this long
const SITE = 'https://readinghisword.com';

$opt = getopt('', ['root:', 'state:', 'no-bundles', 'dry-run', 'report', 'quiet']);
$ROOT = rtrim(isset($opt['root']) ? $opt['root'] : dirname(__DIR__, 2), '/');
$STATE = rtrim(isset($opt['state']) ? $opt['state'] : dirname($ROOT) . '/rhw-app-state', '/');
$DRY = isset($opt['dry-run']);
$QUIET = isset($opt['quiet']);
$BUNDLES = !isset($opt['no-bundles']) && class_exists('ZipArchive');
$APP = $ROOT . '/app/v1';
$t0 = microtime(true);

function say($m) { global $QUIET; if (!$QUIET) echo $m, "\n"; }
function warn($m) { fwrite(STDERR, "make-manifest: $m\n"); }
function fail($m) { warn($m); exit(1); }

if (!is_dir("$ROOT/study")) fail("$ROOT doesn't look like the docroot (no study/ folder). Use --root=.");
if (!is_dir($STATE) && !@mkdir($STATE, 0750, true)) fail("can't create the state folder $STATE");
if (!isset($opt['no-bundles']) && !class_exists('ZipArchive')) warn('ZipArchive is not available; writing the manifest without bundles');

// One run at a time.
$lock = fopen("$STATE/lock", 'c');
if (!$lock || !flock($lock, LOCK_EX | LOCK_NB)) { say('Another run is in progress; nothing to do.'); exit(0); }

/* ------------------------------------------------------------------ */
/* Files and hashes                                                    */
/* ------------------------------------------------------------------ */

$cacheFile = "$STATE/hashes.json";
$CACHE = is_file($cacheFile) ? (json_decode(file_get_contents($cacheFile), true) ?: []) : [];
$SEEN = [];
$HASHED = 0;

/** [bytes, sha256] of a docroot-relative file, from the cache when its size and time are unchanged. */
function fileInfo($rel) {
    global $ROOT, $CACHE, $SEEN, $HASHED;
    $f = "$ROOT/$rel";
    clearstatcache(false, $f);
    $st = @stat($f);
    if (!$st) return null;
    $SEEN[$rel] = true;
    $c = isset($CACHE[$rel]) ? $CACHE[$rel] : null;
    if ($c && $c[0] === $st['mtime'] && $c[1] === $st['size']) return [$c[1], $c[2]];
    $h = hash_file('sha256', $f);
    if ($h === false) return null;
    $HASHED++;
    $CACHE[$rel] = [$st['mtime'], $st['size'], $h];
    return [$st['size'], $h];
}

/** Skip what is never content: dotfiles, scripts, READMEs, backups. */
function wanted($name) {
    return $name !== '' && $name[0] !== '.' && !preg_match('/\.(php|bak|tmp|orig|swp)$|~$|^README/i', $name);
}

/** Files under docroot-relative folder $dir whose path (relative to $dir) matches $re, sorted. Recursive. */
function listFiles($dir, $re = '/./', $recursive = true) {
    global $ROOT;
    $abs = "$ROOT/$dir";
    if (!is_dir($abs)) return [];
    $out = [];
    if ($recursive) {
        $it = new RecursiveIteratorIterator(new RecursiveCallbackFilterIterator(
            new RecursiveDirectoryIterator($abs, FilesystemIterator::SKIP_DOTS),
            function ($f) { return wanted($f->getFilename()); }));
        foreach ($it as $f) {
            if (!$f->isFile()) continue;
            $rel = substr($f->getPathname(), strlen($abs) + 1);
            if (preg_match($re, $rel)) $out[] = $rel;
        }
    } else {
        foreach (scandir($abs) as $n) if (wanted($n) && is_file("$abs/$n") && preg_match($re, $n)) $out[] = $n;
    }
    sort($out, SORT_STRING);
    return $out;
}

function readJson($rel) {
    global $ROOT;
    $f = "$ROOT/$rel";
    return is_file($f) ? json_decode(file_get_contents($f), true) : null;
}

function slug($s) { return trim(preg_replace('/[^a-z0-9]+/', '-', strtolower($s)), '-'); }

/* ------------------------------------------------------------------ */
/* The packs                                                           */
/* ------------------------------------------------------------------ */

$PACKS = [];
/**
 * Add a pack. $base is the URL folder its files are under ('/study/kjv/'); $files are paths relative to it.
 * $default: bundled (shipped in the app), auto (downloaded on first launch when it matches the reader's
 * language) or optional (the reader chooses).
 */
function addPack($id, $kind, $title, $base, $files, $more = []) {
    global $PACKS;
    if (!$files) return;
    $PACKS[$id] = array_merge(['id' => $id, 'kind' => $kind, 'lang' => null, 'title' => $title, 'base' => $base,
        'paths' => array_values(array_unique($files)), 'default' => 'optional', 'requires' => [], 'license' => 'CC0-1.0'], $more);
}
/** Paths relative to a base, for files listed relative to the docroot. */
function under($base, $rels) {
    $b = ltrim($base, '/');
    return array_map(function ($r) use ($b) { return substr($r, strlen($b)); }, array_filter($rels, function ($r) use ($b) { return strpos($r, $b) === 0; }));
}
function existing($rels) { global $ROOT; return array_values(array_filter($rels, function ($r) use ($ROOT) { return is_file("$ROOT/$r"); })); }

// Lessons (from the site build).
addPack('lessons-index', 'lessons', 'Lesson and series lists', '/', existing(['series.json', 'search.json', 'app/v1/lessons/index.json']),
    ['default' => 'bundled']);
addPack('outlines-en', 'outlines', 'Lesson outlines (English)', '/app/v1/lessons/en/', listFiles('app/v1/lessons/en', '/^[A-Za-z0-9_-]+\.html$/', false),
    ['lang' => 'en', 'default' => 'bundled', 'requires' => ['lessons-index']]);

// Interface strings and catalogs (from the site build).
addPack('ui', 'ui', 'Interface languages and Bible catalog', '/app/v1/',
    array_merge(existing(['app/v1/bibles.json']) ? ['bibles.json'] : [], array_map(function ($f) { return "ui/$f"; }, listFiles('app/v1/ui', '/\.json$/', false))),
    ['default' => 'bundled']);

// Translated outlines, one pack per language.
$langNames = [];
foreach ((readJson('app/v1/ui/index.json')['langs'] ?? []) as $l) $langNames[$l['code']] = $l['name'];
foreach (is_dir("$ROOT/study/data/outlines") ? scandir("$ROOT/study/data/outlines") : [] as $code) {
    if (!wanted($code) || !is_dir("$ROOT/study/data/outlines/$code")) continue;
    addPack('outlines-' . strtolower($code), 'outlines', 'Lesson outlines (' . ($langNames[$code] ?? $code) . ')', "/study/data/outlines/$code/",
        listFiles("study/data/outlines/$code", '/^[^\/]+\.(html|json)$/', false),
        ['lang' => $code, 'default' => 'auto', 'requires' => ['lessons-index'], 'license' => 'CC0-1.0', 'machineTranslated' => true]);
}

// Figures for the outlines, the reading plans, and the small study files every study pack needs.
addPack('figures', 'figures', 'Maps, charts and pictures in the lessons', '/study/',
    array_merge(existing(['study/data/dick-figures.json']) ? ['data/dick-figures.json'] : [], array_map(function ($f) { return "figures/$f"; }, listFiles('study/figures'))),
    ['default' => 'bundled']);
addPack('plans', 'plans', 'Reading plans', '/study/data/extra/plans/', listFiles('study/data/extra/plans', '/\.json$/', false), ['default' => 'bundled']);
addPack('study-core', 'study-core', 'Bible book list and study sizes', '/study/data/', array_map(function ($r) { return substr($r, 11); },
    existing(['study/data/meta.json', 'study/data/sizes.json'])), ['default' => 'bundled']);

// Bibles: every version in the catalog that the server stores as /study/<dir>/<Book>.json.
$cat = readJson('app/v1/bibles.json');
if (!$cat) warn('app/v1/bibles.json is missing (the site build writes it); no Bible packs this run');
foreach (($cat['bibles'] ?? []) as $b) {
    $dir = $b['dir'];
    if (!preg_match('/^[a-z0-9]+$/', $dir)) continue;
    $default = !empty($b['bundled']) ? 'bundled' : (!empty($b['defaultFor']) ? 'auto' : 'optional');
    $more = ['lang' => $b['lang'], 'default' => $default, 'license' => $b['license'], 'bibleId' => $b['id'], 'short' => $b['short']];
    if (!empty($b['defaultFor'])) $more['defaultFor'] = $b['defaultFor'];
    if (!empty($b['scope'])) $more['scope'] = $b['scope'];
    addPack("bible-$dir", 'bible', $b['name'], "/study/$dir/", listFiles("study/$dir", '/^[1-3A-Z][A-Za-z0-9]{2}\.json$/', false), $more);
}

// Study Tools data: one pack per Bible book (interlinear, commentaries, cross-references), and the rest.
$meta = readJson('study/data/meta.json');
$books = $meta['books'] ?? [];
foreach ($books as $bk) {
    $s = $bk['slug'];
    addPack("study-$s", 'study-book', $bk['name'] . ': interlinear, commentaries, cross-references', "/study/data/$s/",
        listFiles("study/data/$s", '/^\d+\.json$/', false), ['requires' => ['study-core'], 'book' => $bk['id']]);
}
addPack('words', 'words', 'Word studies (Hebrew and Greek lexicons and concordance)', '/study/data/words/', listFiles('study/data/words', '/\.json$/', false));
addPack('audio', 'audio', 'Pronunciations of Hebrew and Greek words', '/study/',
    array_merge(existing(['study/data/audio.json']) ? ['data/audio.json'] : [], array_map(function ($f) { return "audio/$f"; }, listFiles('study/audio', '/\.mp3$/', false))),
    ['requires' => ['words']]);
addPack('dict', 'dict', 'Bible dictionaries (Easton, Smith, ISBE)', '/study/data/dict/', listFiles('study/data/dict', '/\.json$/'));
addPack('topics', 'topics', "Nave's topics and the harmony of the Gospels", '/study/data/',
    array_merge(array_map(function ($f) { return "topics/$f"; }, listFiles('study/data/topics', '/\.json$/')),
        existing(['study/data/extra/harmony.json']) ? ['extra/harmony.json'] : []));
foreach ($books as $bk) {
    $s = $bk['slug'];
    $idx = "study/data/images/bypassage/$s.json";
    $j = readJson($idx);
    if (!$j) continue;
    $files = [$idx];
    foreach ($j as $list) foreach ((array)$list as $im) if (is_array($im) && isset($im[2]) && is_string($im[2])) $files[] = ltrim($im[2], '/');
    addPack("images-$s", 'images', $bk['name'] . ': teaching pictures', '/study/', under('/study/', existing(array_unique($files))));
}

// Sermons: the by-passage indexes; the English sermons grouped by preacher; each language's sermons.
addPack('sermons-index', 'sermons-index', 'Sermons by passage (lists)', '/study/data/sermons/', listFiles('study/data/sermons', '/\.json$/', false),
    ['default' => 'auto']);
$byPreacher = [];
foreach ($books as $bk) {
    foreach ((readJson("study/data/sermons/{$bk['slug']}.json") ?: []) as $list) foreach ((array)$list as $sm) {
        if (is_array($sm) && !empty($sm['id']) && !empty($sm['by'])) $byPreacher[$sm['id']] = $sm['by'];
    }
}
// Grouped by the sermon id's prefix ("spurgeon-0660" → sermons-by-spurgeon): ASCII, and stable when a display name
// changes. The title uses the preacher's name from the passage indexes.
$groups = [];
foreach (listFiles('study/sermons', '/\.html$/', false) as $f) {
    $id = substr($f, 0, -5);
    $g = slug(preg_replace('/-\d+[a-z]?$/', '', $id)) ?: 'more';
    $groups[$g]['files'][] = $f;
    if (empty($groups[$g]['by']) && !empty($byPreacher[$id])) $groups[$g]['by'] = $byPreacher[$id];
}
ksort($groups);
foreach ($groups as $g => $x) {
    addPack("sermons-by-$g", 'sermons', 'Sermons by ' . ($x['by'] ?? $g), '/study/sermons/', $x['files'], ['requires' => ['sermons-index']]);
}
foreach (is_dir("$ROOT/study/sermons") ? scandir("$ROOT/study/sermons") : [] as $code) {
    if (!wanted($code) || !is_dir("$ROOT/study/sermons/$code")) continue;
    addPack('sermons-' . strtolower($code), 'sermons-lang', 'Sermons (' . ($langNames[$code] ?? $code) . ')', "/study/sermons/$code/",
        listFiles("study/sermons/$code", '/\.html$/', false), ['lang' => $code, 'requires' => ['sermons-index']]);
}
addPack('bios', 'bios', 'About the commentators and preachers', '/study/',
    array_merge(array_map(function ($f) { return "commentators/$f"; }, listFiles('study/commentators')),
        array_map(function ($f) { return "preachers/$f"; }, listFiles('study/preachers'))), ['default' => 'auto']);

/* ------------------------------------------------------------------ */
/* Pack lists                                                          */
/* ------------------------------------------------------------------ */

/** Write $content to $file only if it differs (keeps the mtime and ETag of unchanged files). Atomic. */
function put($file, $content) {
    global $DRY;
    if (is_file($file) && file_get_contents($file) === $content) return false;
    if ($DRY) return true;
    if (!is_dir(dirname($file))) mkdir(dirname($file), 0755, true);
    $tmp = $file . '.tmp' . getmypid();
    if (file_put_contents($tmp, $content) === false || !rename($tmp, $file)) { @unlink($tmp); fail("can't write $file"); }
    return true;
}
$J = JSON_UNESCAPED_SLASHES | JSON_UNESCAPED_UNICODE;

$changed = [];
$entries = [];
foreach ($PACKS as $id => $p) {
    $files = [];
    $bytes = 0;
    $root = ltrim($p['base'], '/');
    foreach ($p['paths'] as $rel) {
        $info = fileInfo($root . $rel);
        if (!$info) { warn("$id: can't read $root$rel; left out"); continue; }
        $files[] = ['p' => $rel, 'b' => $info[0], 'h' => $info[1]];
        $bytes += $info[0];
    }
    if (!$files) continue;
    usort($files, function ($a, $b) { return strcmp($a['p'], $b['p']); });
    $canon = implode("\n", array_map(function ($f) { return "{$f['p']}\t{$f['b']}\t{$f['h']}"; }, $files)) . "\n" . $p['base'];
    $version = substr(hash('sha256', $canon), 0, 16);
    $list = json_encode(['id' => $id, 'version' => $version, 'base' => $p['base'], 'files' => $files], $J);
    if (put("$APP/packs/$id.json", $list)) $changed[] = $id;
    $e = ['id' => $id, 'kind' => $p['kind']];
    if ($p['lang']) $e['lang'] = $p['lang'];
    $e += ['title' => $p['title'], 'version' => $version, 'bytes' => $bytes, 'files' => count($files), 'list' => "packs/$id.json",
        'base' => $p['base'], 'default' => $p['default'], 'requires' => $p['requires'], 'license' => $p['license']];
    foreach (['bibleId', 'short', 'scope', 'defaultFor', 'book', 'machineTranslated'] as $k) if (isset($p[$k])) $e[$k] = $p[$k];
    $entries[$id] = ['entry' => $e, 'list' => $list, 'files' => $files];
}

// A pack can only require packs that exist this run (e.g. audio requires words only where words is published).
foreach ($entries as &$x) $x['entry']['requires'] = array_values(array_filter($x['entry']['requires'], function ($r) use ($entries) { return isset($entries[$r]); }));
unset($x);

/* ------------------------------------------------------------------ */
/* Bundles: one zip per pack version, in the .rhwpack layout           */
/*   rhwpack.json        {format, app, created, packs: [manifest entry]} */
/*   packs/<id>.json     the pack list, exactly as served               */
/*   <id>/<p>            every file                                     */
/* ------------------------------------------------------------------ */

$bundleState = is_file("$STATE/bundles.json") ? (json_decode(file_get_contents("$STATE/bundles.json"), true) ?: []) : [];
$built = 0;
if ($BUNDLES) {
    foreach ($entries as $id => &$x) {
        $name = "$id-{$x['entry']['version']}.zip";
        $file = "$APP/bundles/$name";
        if (!is_file($file) || !isset($bundleState[$name]) || $bundleState[$name]['b'] !== filesize($file)) {
            if ($DRY) { $x['entry']['bundle'] = "bundles/$name"; continue; }
            if (!is_dir("$APP/bundles")) mkdir("$APP/bundles", 0755, true);
            $tmp = "$file.tmp" . getmypid();
            @unlink($tmp);
            $z = new ZipArchive();
            if ($z->open($tmp, ZipArchive::CREATE) !== true) { warn("$id: can't create $tmp"); continue; }
            $z->addFromString('rhwpack.json', json_encode(['format' => 1, 'app' => 'readinghisword', 'created' => gmdate('Y-m-d\TH:i:s\Z'),
                'packs' => [$x['entry']]], $J | JSON_PRETTY_PRINT));
            $z->addFromString("packs/$id.json", $x['list']);
            $root = ltrim($x['entry']['base'], '/');
            foreach ($x['files'] as $f) {
                $z->addFile("$ROOT/$root{$f['p']}", "$id/{$f['p']}");
                // Already-compressed files are stored as they are.
                if (preg_match('/\.(mp3|jpe?g|png|gif|webp|woff2?|zip)$/i', $f['p'])) $z->setCompressionName("$id/{$f['p']}", ZipArchive::CM_STORE);
            }
            if (!$z->close() || !rename($tmp, $file)) { @unlink($tmp); warn("$id: bundle failed"); continue; }
            $bundleState[$name] = ['b' => filesize($file), 'h' => hash_file('sha256', $file)];
            $built++;
        }
        $x['entry']['bundle'] = "bundles/$name";
        if (isset($bundleState[$name])) { $x['entry']['bundleBytes'] = $bundleState[$name]['b']; $x['entry']['bundleHash'] = $bundleState[$name]['h']; }
    }
    unset($x);
}

/* ------------------------------------------------------------------ */
/* Manifest (written last, and only when something in it changed)     */
/* ------------------------------------------------------------------ */

$old = readJson('app/v1/manifest.json');
$packs = array_values(array_map(function ($x) { return $x['entry']; }, $entries));
$now = time();
// A pack that disappeared stays listed, marked retired, for a year (pack ids never change or get reused).
foreach (($old['packs'] ?? []) as $op) {
    if (isset($entries[$op['id']])) continue;
    // The first manifest (Dec 20, 2026, an hour before any app read it) grouped sermons by name; forget those ids.
    if (strpos($op['id'], 'sermons-by-') === 0 && ($old['generated'] ?? '') < '2026-12-20T04:00:00Z') continue;
    if (empty($op['retired'])) { $op['retired'] = true; $op['retiredAt'] = gmdate('Y-m-d\TH:i:s\Z', $now); }
    if ($now - strtotime($op['retiredAt']) < RETIRED_KEEP) $packs[] = $op;
}
$body = ['format' => FEED_FORMAT, 'minAppVersion' => MIN_APP_VERSION, 'site' => SITE, 'packs' => $packs];
$same = $old && isset($old['packs']) && json_encode(array_diff_key($old, ['generated' => 1]), $J) === json_encode($body, $J);
$wrote = false;
if (!$same) $wrote = put("$APP/manifest.json", json_encode(['format' => FEED_FORMAT, 'generated' => gmdate('Y-m-d\TH:i:s\Z', $now)] + $body, $J));

// Bundles no longer in the manifest: deleted after a grace period, so downloads already started can finish.
$keep = [];
foreach ($packs as $p) if (!empty($p['bundle'])) $keep[basename($p['bundle'])] = true;
$sup = is_file("$STATE/superseded.json") ? (json_decode(file_get_contents("$STATE/superseded.json"), true) ?: []) : [];
$removed = 0;
foreach (is_dir("$APP/bundles") ? scandir("$APP/bundles") : [] as $n) {
    if (!preg_match('/^[a-z0-9-]+-[0-9a-f]{16}\.zip$/', $n) || isset($keep[$n])) { unset($sup[$n]); continue; }
    if (!isset($sup[$n])) $sup[$n] = $now;
    elseif ($now - $sup[$n] > BUNDLE_GRACE && !$DRY) { @unlink("$APP/bundles/$n"); unset($sup[$n], $bundleState[$n]); $removed++; }
}
foreach (array_keys($sup) as $n) if (!is_file("$APP/bundles/$n")) unset($sup[$n]);

if (!$DRY) {
    $CACHE = array_intersect_key($CACHE, $SEEN);
    put($cacheFile, json_encode($CACHE, $J));
    put("$STATE/bundles.json", json_encode($bundleState, $J));
    put("$STATE/superseded.json", json_encode($sup, $J));
}

if (isset($opt['report'])) {
    $tot = 0;
    foreach ($packs as $p) {
        if (!empty($p['retired'])) continue;
        printf("%-34s %-13s %-9s %6d files %10.1f MB%s\n", $p['id'], $p['kind'], $p['default'], $p['files'], $p['bytes'] / 1048576,
            isset($p['bundleBytes']) ? sprintf('  (bundle %.1f MB)', $p['bundleBytes'] / 1048576) : '');
        $tot += $p['bytes'];
    }
    printf("%d packs, %.1f MB\n", count($packs), $tot / 1048576);
}
say(sprintf('%s%d packs; %d pack lists changed; %d files hashed; %d bundles built, %d removed; manifest %s (%.1fs)',
    $DRY ? '[dry run] ' : '', count($entries), count($changed), $HASHED, $built, $removed,
    $same ? 'unchanged' : ($wrote ? 'written' : 'unchanged'), microtime(true) - $t0));
