<?php
/**
 * novarobots.de — punkt wdrożeniowy po stronie serwera.
 *
 * Pobiera gałąź z GitHuba po HTTPS i kopiuje zawartość katalogu `site/`
 * (gotowa strona) do katalogu, w którym leży ten plik. To serwer sięga
 * po zmiany, więc nie potrzeba FTP z zewnątrz ani hasła poza hostingiem.
 *
 * INSTALACJA
 *   Wgraj ten plik bez zmian do domains/novarobots.de/public_html.
 *   Plik nie zawiera tokenu, tylko jego skrót SHA-256 (TOKEN_SHA256), więc może
 *   leżeć publicznie. GitHub wysyła token z sekretu DEPLOY_TOKEN, a skrypt porównuje skróty.
 *
 * Bez poprawnego tokenu skrypt nie robi nic i zwraca 403.
 * Usuwa tylko pliki, które sam wcześniej wgrał (lista w wdrozenie-lista.php),
 * a których nie ma już w nowej wersji. Innych plików na serwerze nie rusza.
 */

declare(strict_types=1);

// ─────────────────────────────────────────────────────────────
//  KONFIGURACJA
// ─────────────────────────────────────────────────────────────

const TOKEN_SHA256 = '0ab394e5cabefabb1a41f5c8fcc7b39da83b3aec7654a29c01730bfd777c2e77';
const REPO       = 'oliwierels/33bots';
const GALAZ      = 'claude/novarobots-de';
const PODKATALOG = 'site';           // w repozytorium: gotowa strona
const KATALOG    = __DIR__;          // na serwerze: gdzie lądują pliki strony
const LISTA      = __DIR__ . '/wdrozenie-lista.php';
const LIMIT_MB   = 200;              // bezpiecznik na rozmiar pobrania
const CHRONIONE  = ['deploy.php', 'wdrozenie-lista.php'];

// ─────────────────────────────────────────────────────────────

set_time_limit(600);
ignore_user_abort(true);
header('Content-Type: text/plain; charset=utf-8');
header('X-Robots-Tag: noindex');

$podany = $_GET['token'] ?? $_POST['token'] ?? '';

if (strlen(TOKEN_SHA256) !== 64) {
    http_response_code(500);
    exit("Skrypt nie został skonfigurowany — brak skrótu tokenu.\n");
}
if (!is_string($podany) || strlen($podany) < 16 || !hash_equals(TOKEN_SHA256, hash('sha256', $podany))) {
    http_response_code(403);
    exit("Brak dostępu.\n");
}

$start = microtime(true);
$log = static function (string $tekst): void {
    echo $tekst . "\n";
    if (ob_get_level() > 0) { ob_flush(); }
    flush();
};

if (isset($_GET['test'])) {
    $log('Token poprawny.');
    $log('PHP: ' . PHP_VERSION);
    $log('ZipArchive: ' . (class_exists('ZipArchive') ? 'dostępny' : 'BRAK — wdrożenie się nie uda'));
    $log('cURL: ' . (function_exists('curl_init') ? 'dostępny' : 'BRAK'));
    $log('Katalog docelowy: ' . KATALOG);
    $log('Zapis do katalogu: ' . (is_writable(KATALOG) ? 'możliwy' : 'ZABLOKOWANY — sprawdź uprawnienia'));
    $log('Katalog tymczasowy: ' . sys_get_temp_dir() . (is_writable(sys_get_temp_dir()) ? ' (zapisywalny)' : ' (BRAK ZAPISU)'));
    exit;
}

if (!class_exists('ZipArchive') || !function_exists('curl_init')) {
    http_response_code(500);
    exit("Brak ZipArchive albo cURL — bez nich nie pobiorę i nie rozpakuję paczki.\n");
}

function usunKatalog(string $sciezka): void
{
    if (!is_dir($sciezka)) { @unlink($sciezka); return; }
    foreach (scandir($sciezka) ?: [] as $wpis) {
        if ($wpis === '.' || $wpis === '..') continue;
        usunKatalog($sciezka . '/' . $wpis);
    }
    @rmdir($sciezka);
}

// ── 1. Pobranie paczki z GitHuba ──
$adres = sprintf('https://codeload.github.com/%s/zip/refs/heads/%s', REPO, GALAZ);
$plikZip = tempnam(sys_get_temp_dir(), 'novarobots_') ?: sys_get_temp_dir() . '/novarobots.zip';
$log('Pobieram wersję z gałęzi ' . GALAZ . '…');

$uchwyt = fopen($plikZip, 'wb');
if ($uchwyt === false) {
    http_response_code(500);
    exit("Nie mogę utworzyć pliku tymczasowego.\n");
}
$ch = curl_init($adres);
curl_setopt_array($ch, [
    CURLOPT_FILE           => $uchwyt,
    CURLOPT_FOLLOWLOCATION => true,
    CURLOPT_MAXREDIRS      => 5,
    CURLOPT_TIMEOUT        => 300,
    CURLOPT_CONNECTTIMEOUT => 30,
    CURLOPT_USERAGENT      => 'novarobots-deploy',
    CURLOPT_FAILONERROR    => true,
]);
$ok = curl_exec($ch);
$blad = curl_error($ch);
$kod = (int) curl_getinfo($ch, CURLINFO_RESPONSE_CODE);
curl_close($ch);
fclose($uchwyt);

if ($ok === false) {
    @unlink($plikZip);
    http_response_code(502);
    exit("Pobieranie nie powiodło się (HTTP $kod): $blad\n");
}
$rozmiarMB = round(filesize($plikZip) / 1048576, 1);
if ($rozmiarMB > LIMIT_MB) {
    @unlink($plikZip);
    http_response_code(500);
    exit("Paczka waży {$rozmiarMB} MB — powyżej ustawionego limitu.\n");
}
$log("Pobrano {$rozmiarMB} MB.");

// ── 2. Rozpakowanie do katalogu tymczasowego ──
$tymczasowy = sys_get_temp_dir() . '/novarobots_rozpakowane_' . bin2hex(random_bytes(4));
@mkdir($tymczasowy, 0755, true);
$zip = new ZipArchive();
if ($zip->open($plikZip) !== true) {
    @unlink($plikZip);
    usunKatalog($tymczasowy);
    http_response_code(500);
    exit("Nie mogę otworzyć pobranej paczki.\n");
}
$zip->extractTo($tymczasowy);
$zip->close();
@unlink($plikZip);

// GitHub pakuje zawartość w jeden katalog nadrzędny; strona leży w nim w PODKATALOG.
$zrodlo = null;
foreach (scandir($tymczasowy) ?: [] as $wpis) {
    if ($wpis !== '.' && $wpis !== '..' && is_dir($tymczasowy . '/' . $wpis . '/' . PODKATALOG)) {
        $zrodlo = $tymczasowy . '/' . $wpis . '/' . PODKATALOG;
        break;
    }
}
if ($zrodlo === null || !is_file($zrodlo . '/index.html') || !is_file($zrodlo . '/sitemap.xml')) {
    usunKatalog($tymczasowy);
    http_response_code(500);
    exit("Paczka nie zawiera gotowej strony (" . PODKATALOG . "/index.html i sitemap.xml). Nic nie zmieniłem.\n");
}

// ── 3. Kopiowanie plików ──
$skopiowane = 0;
$bezZmian   = 0;
$bledy      = 0;
$nowaLista  = [];

$iterator = new RecursiveIteratorIterator(
    new RecursiveDirectoryIterator($zrodlo, FilesystemIterator::SKIP_DOTS),
    RecursiveIteratorIterator::SELF_FIRST
);
foreach ($iterator as $element) {
    /** @var SplFileInfo $element */
    $wzgledna = ltrim(str_replace('\\', '/', substr($element->getPathname(), strlen($zrodlo))), '/');
    if ($wzgledna === '' || in_array($wzgledna, CHRONIONE, true)) continue;
    $cel = KATALOG . '/' . $wzgledna;

    if ($element->isDir()) {
        if (!is_dir($cel)) @mkdir($cel, 0755, true);
        continue;
    }
    $nowaLista[] = $wzgledna;

    if (is_file($cel) && filesize($cel) === $element->getSize()
        && md5_file($cel) === md5_file($element->getPathname())) {
        $bezZmian++;
        continue;
    }
    $katalogCelu = dirname($cel);
    if (!is_dir($katalogCelu)) @mkdir($katalogCelu, 0755, true);
    if (@copy($element->getPathname(), $cel)) {
        $skopiowane++;
    } else {
        $bledy++;
        $log('  UWAGA: nie udało się zapisać ' . $wzgledna);
    }
}
usunKatalog($tymczasowy);

// ── 4. Sprzątanie: tylko pliki z poprzedniego wdrożenia, których już nie ma ──
$usuniete = 0;
$staraLista = [];
if (is_file(LISTA)) {
    $tresc = (string) file_get_contents(LISTA);
    $json = substr($tresc, (int) strpos($tresc, "\n") + 1);
    $staraLista = json_decode($json, true) ?: [];
}
if ($bledy === 0) {
    foreach (array_diff($staraLista, $nowaLista) as $stary) {
        if (str_contains($stary, '..') || in_array($stary, CHRONIONE, true)) continue;
        if (is_file(KATALOG . '/' . $stary) && @unlink(KATALOG . '/' . $stary)) {
            $usuniete++;
            $log('  usunięto: ' . $stary);
        }
    }
}
file_put_contents(LISTA, "<?php http_response_code(404); exit; ?>\n" . json_encode(array_values($nowaLista), JSON_UNESCAPED_SLASHES | JSON_UNESCAPED_UNICODE));

$czas = round(microtime(true) - $start, 1);
$log('');
$log($bledy === 0 ? '=== WDROŻENIE ZAKOŃCZONE ===' : '=== WDROŻENIE Z BŁĘDAMI ===');
$log("Zaktualizowane pliki: {$skopiowane}");
$log("Bez zmian: {$bezZmian}");
$log("Usunięte stare pliki: {$usuniete}");
$log("Błędy zapisu: {$bledy}");
$log("Czas: {$czas} s");
