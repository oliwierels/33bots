# novarobots.de

Statyczna strona NovaRobots: wynajem humanoidalnego robota Unitree G1 z operatorem na eventy w Niemczech.
Strona ma 23 strony: 20 indeksowanych (tyle adresów jest w `sitemap.xml`) i 3 z noindex (`/impressum/`, `/datenschutz/`, `/404.html`). Każdy tekst jest napisany od zera po niemiecku i opiera się tylko na potwierdzonych faktach. Wygląd v3 (grudzień 2026, „techniczny edytorial”, na wzór robonova.pl): papier i tusz, wąska czcionka Big Shoulders w wersalikach, linie włosowe, kanciaste formy, jeden akcent (ultramaryna). Na stronie głównej robot jako „duch” 3D z otwartych danych Unitree (`medien/nova`, licencja BSD-3 w Impressum).

## Struktura

| Ścieżka | Co to jest |
|---|---|
| `seiten/*.html` | Treść każdej strony. Na górze jest nagłówek `<!--meta {json}-->`: title, description, FAQ, zdjęcia, okruszki. |
| `build.py` | Generator. Wspólne elementy (head, nawigacja, formularz, stopka, JSON-LD, sitemap) są tylko tutaj. |
| `nova.css` | Całe CSS strony (od v3 bez stylów kitu). |
| `nova.js` | Panel dostępności, klipy wideo, model 3D ładowany dopiero po pierwszej interakcji. |
| `kit/` | Nienaruszone pliki kitu; na serwer idzie już tylko `system.js` (menu, formularz). |
| `medien/nova/` | Model 3D `g1.glb`, program `geist.js` (three.js), stopklatka `geist*.webp`, rysunek techniczny, licencja Unitree. |
| `fonts/` | Big Shoulders i Hanken Grotesk (OFL), hostowane lokalnie, bez Google Fonts. |
| `medien/` | Zdjęcia (webp oraz wersje -480) i wideo z naszych realizacji, a także logo. |
| `statisch/` | `.htaccess`, `robots.txt`, favicony i jawny klucz IndexNow (`<klucz>.txt`, treść pliku = jego nazwa). Wszystko stąd trafia do głównego katalogu `site/`. |
| `site/` | **Gotowa strona do wgrania na serwer** (wynik `python3 build.py`). |
| `lastmod.json` | Data zmiany każdej strony. Zmienia się tylko wtedy, gdy zmieni się treść. |
| `werkzeuge/` | Skrypty: ikony i testy wszystkich podstron. |
| `entwuerfe/` | Strony gotowe, ale wstrzymane (nie trafiają do `site/`). `33-roboter-mieten-dresden.html` czeka na decyzję o zdjęciach z Dresdner Schlössernacht: na koszulce robota widać napis „robotollern”. Żeby ją opublikować, przenieś plik do `seiten/` i dopisz Dresden w `FUSS_SPALTEN` w `build.py`. Od 30.12.2026 żadna żywa strona nie używa czterech zdjęć z tym napisem (`dresdner-schloessernacht-gaeste`, `dresdner-schloessernacht-ballsaal`, `schloessernacht-krone`, `schloessernacht-roter-teppich`) ani `schloessernacht-selfies` (ścianka sponsorów); pliki zostały w `medien/img/` do decyzji. Referencję ilustruje tylko `dresdner-schloessernacht-nacht` (bez napisów). Szkic nadal używa starych zdjęć. |

Budowanie: `python3 build.py` (potrzebuje Pythona 3 i ImageMagick `identify`). Ostrzeżenia (długość title i description, duplikaty, brakujące zdjęcia, pozostawione placeholdery) wypisuje na końcu.

## Mapa adresów (jedna intencja = jeden adres)

| Adres | Główna fraza z raportu |
|---|---|
| `/` | roboter mieten, humanoiden roboter mieten |
| `/preise/` | roboter mieten kosten / preis |
| `/unitree-g1-mieten/` | unitree g1 mieten |
| `/messeroboter-mieten/` | roboter mieten für messe, messeroboter mieten |
| `/roboter-firmenfeier/` | roboter firmenfeier |
| `/roboter-weihnachtsfeier/` | roboter weihnachtsfeier |
| `/roboter-hochzeit/` | roboter hochzeit mieten |
| `/roboter-moderator/` | roboter moderator, konferenz, gala |
| `/roboter-show/` | roboter show |
| `/roboter-mieten-berlin/`, `/roboter-mieten-muenchen/`, `/roboter-mieten-frankfurt/` | roboter mieten + miasto; targi danego miasta (daty potwierdzone u organizatorów, stan 12.2026), lokalne zasady targów, ceny z dojazdem |
| `/referenzen/`, `/ablauf/`, `/ueber-uns/`, `/kontakt/` | zaufanie, planowanie, kontakt |
| `/partner/` | program partnerski dla firm budujących stoiska i agencji (formularz na ten sam adres Formspree, pole `anfrageart=Partnerprogramm`) |
| `/magazin/` + 2 artykuły | unitree g1, humanoider roboter kaufen |
| `/impressum/`, `/datenschutz/`, `/404.html` | noindex |

## Przed uruchomieniem (do zrobienia przez Ciebie)

1. **Dane firmy w Impressum** (`config.json` → `firma`). Wpisałem dane 33Bots Bartosz Wysocki z obecnego Impressum 33bots.de. Jeśli novarobots.de ma prowadzić inna firma, zmień je i przebuduj stronę.
2. **Skrzynka `kontakt@novarobots.de`** u cyber_Folks. Bez niej linki mailto i adres w Impressum nie działają.
3. **Formularz.** Wysyła do Formspree `mnjwvray`, czyli do tej samej skrzynki co 33bots. W ustawieniach Formspree dodaj domenę novarobots.de do dozwolonych. Polityka prywatności wspomina transfer do USA: sprawdź podstawę prawną (EU-U.S. Data Privacy Framework albo standardowe klauzule umowne).
4. **Ceny brutto dla par młodych.** Na `/roboter-hochzeit/` są ceny z 19% VAT (2.975 €), bo niemieckie prawo (PAngV) wymaga dla klientów prywatnych ceny brutto. Potwierdź z księgowością stawkę i miejsce opodatkowania usługi dla klienta prywatnego.
5. **Hosting cyber_Folks.** Wgraj **zawartość** katalogu `site/` (razem z ukrytym `.htaccess`) do katalogu domeny. Włącz SSL (Let's Encrypt) i dopiero potem przekierowanie na https z `.htaccess`.
6. **Search Console.** Dodaj usługę domenową `novarobots.de` (weryfikacja przez DNS TXT u cyber_Folks) i zgłoś `https://novarobots.de/sitemap.xml`. Nie używaj Indexing API. Prośbę o indeksowanie wyślij tylko dla strony głównej.
7. **Bing Webmaster Tools.** Zaimportuj usługę z GSC.
8. **Katalogi** (z raportu, sekcja 8): wpis na robot-rentals.com (33bots już tam jest; dopisz albo zmień adres na novarobots.de), bvents.de, kennstdueinen.de (darmowy), messen.de (599 €/rok, decyzja biznesowa).
9. **Zdjęcia psa-robota.** Strony `/roboterhund-mieten/` celowo nie ma, bo nie mamy ani jednego zdjęcia Go2 z realizacji. Pies jest opisany jako dodatek na `/preise/`. Zdjęcia z eventu odblokują tę stronę.

## Wdrożenie na cyber_Folks (automatyczne)

Tak samo jak przy 33bots.pl: po każdej zmianie na gałęzi `claude/novarobots-de` GitHub sprawdza gotową stronę i puka do `https://novarobots.de/deploy.php`. Serwer sam pobiera paczkę z GitHuba i kopiuje zawartość `site/` do `public_html`. Usuwa tylko pliki, które sam wcześniej wgrał.

- Workflow: `.github/workflows/wdrozenie.yml`. Korzysta z istniejącego sekretu `DEPLOY_TOKEN`, więc nie trzeba dodawać nowych sekretów.
- Skrypt serwera: `narzedzia-serwer/deploy.php`. Zawiera tylko skrót SHA-256 tokenu, a nie sam token, więc wgrywa się go bez zmian prosto z repozytorium.
- Dopóki `deploy.php` nie odpowiada, workflow pomija wdrożenie i kończy się na zielono.
- Po wdrożeniu dwa kroki, które niczego nie cofają ani nie blokują (`continue-on-error`): kontrola wszystkich adresów z sitemapy na żywej stronie (200, ten sam title, brak noindex, canonical, jeden h1, prawdziwe 404, jedno 301 z http://www) oraz zgłoszenie do IndexNow adresów, których `lastmod` zmienił się względem poprzedniego commita (Bing, Seznam, Yandex; Google z tego nie korzysta).

Jednorazowo w panelu cyber_Folks:
1. Serwery DNS domeny novarobots.de: `ns1.cyberfolks.pl`, `ns2.cyberfolks.pl`, `ns3.cyberfolks.pl`. Dziś domena nie ma serwerów DNS, a rejestr podaje tylko adres parkingu rejestratora (109.234.110.254, Key-Systems).
2. W DirectAdmin hostingu z 33bots.pl dodaj domenę `novarobots.de`.
3. Po propagacji DNS włącz SSL Let's Encrypt dla `novarobots.de` i `www.novarobots.de`. To musi nastąpić przed wdrożeniem, bo `.htaccess` przekierowuje wszystko na https.
4. Wgraj `narzedzia-serwer/deploy.php` bez zmian do `domains/novarobots.de/public_html`.
5. Pierwsze wdrożenie: Actions → „Wdrożenie novarobots.de na cyber_Folks” → Run workflow. Albo napisz do mnie.

## Druga fala (nie publikować na start)

- Strony miast: Berlin, Hamburg, München, Dresden, potem Frankfurt, Köln, Düsseldorf. Każda tylko z prawdziwą treścią lokalną: realizacja w tym mieście albo terminy targów potwierdzone u organizatora. Bez szablonu z podmienioną nazwą miasta, bo to zabiło 33bots.de.
- Artykuł „Weihnachtsfeier Ideen Firma” (1.000 wyszukiwań/mies.): publikacja najpóźniej w lipcu i sierpniu 2027.
- Artykuł „Messestand Ideen” przed sezonem targowym (listopad–grudzień i czerwiec–lipiec).

## Ceny i kalkulator (`/preise/#rechner`)

Wzór jest taki sam jak w kalkulatorze robonova.pl, tylko w euro i z dojazdem liczonym od polskiej granicy. Wszystkie liczby są w `config.json`, więc zmiana jednej wartości i przebudowa aktualizuje całą stronę: teksty, przykłady, FAQ i JSON-LD.

| Pozycja | Wartość | Skąd |
|---|---|---|
| Występ 2 godz. | od 1 500 € netto | Twoja decyzja („pricing od 1500 €”), minimum jak „małe pakiety” na robonova.pl |
| Występ 4 godz. | od 1 900 € | 75% ceny dnia, zaokrąglone w górę do pełnych setek (jak robonova) |
| Cały dzień (8 godz.) | od 2 500 € | Dotychczasowa cena dnia w DE |
| Od 2 dni | −15% na występ | Dotychczasowa zasada w DE |
| Dojazd | 0,35 €/km w obie strony od granicy | 1,5 zł/km z robonova.pl przy kursie około 4,25 zł/€ |
| Powyżej 300 km | jeden przejazd plus nocleg ekipy 70 € za dzień | Tak samo jak robonova (300 zł) |
| Limit | dojazd najwyżej 30% kwoty, inaczej kwota rośnie | Tak samo jak robonova |

- Odległości: trasa drogowa (OSRM) z najbliższego przejścia na autostradzie (A4 Görlitz, A15 Forst, A12 Frankfurt/Oder, A11 Pomellen) do 163 miast ze wszystkich 16 landów (duże miasta, miasta regionalne i miejsca eventowe, np. Binz, Warnemünde, Garmisch-Partenkirchen, Baden-Baden, Konstanz), zaokrąglona do 10 km. W kalkulatorze miasta są pogrupowane według landów. Dane są w `entfernungen.json`, a skrypt w gałęzi `diagnoza-domen` (`badania/de_entfernungen.py`).
- Kalkulator ma listę 163 miast i „Schnellwahl” z 8 dużymi miastami (lista `SCHNELLWAHL` w `build.py`). Przycisk „Preis in die Anfrage übernehmen” wpisuje wynik do formularza zapytania.
- `build.py` przy każdej budowie liczy 777 kombinacji naraz w `rechner.js` (przeglądarka) i w Pythonie (teksty na stronie). Jeśli wyniki się różnią, wypisuje ostrzeżenie.
- **Do potwierdzenia:** stawka za km i nocleg w Niemczech (przeliczone z polskich), a także czy „od 1 500 €” ma oznaczać występ 2-godzinny (tak przyjąłem) czy cały dzień.

## Czego strona świadomie nie robi

- Brak ciasteczek, trackingu i zasobów z cudzych serwerów (fonty, wideo i zdjęcia są lokalne), więc nie potrzebuje bannera cookies.
- Brak hreflang do 33bots i robonova, bo nie ma linków zwrotnych.
- Brak numeru telefonu, bo nie podałeś numeru dla DE.
- Na stronie wesel ceny są brutto (PAngV, klienci prywatni). Wszędzie indziej netto.
- Brak opinii, ocen i liczb, których nie da się potwierdzić. Każda liczba na stronie pochodzi z naszych realizacji albo ze źródła podanego w tekście.

## Gałąź

Kod i gotowa strona leżą na gałęzi `claude/novarobots-de` w repo `oliwierels/33bots`. To osobna gałąź bez wspólnej historii z polską stroną, więc nie trafia na 33bots.pl.

## Testy

- Strona główna: `node <skill>/scripts/gate.mjs site/index.html` → `GATE: PASS`. Jeden zatwierdzony wyjątek: test hero-lines wypełnia h1 do 45 znaków, a prawdziwy h1 ma 36 znaków i 3 linie (`.taste-skill/waivers.json`).
- Podstrony: `werkzeuge/pruefe_seiten.sh` (układ w 5 rozmiarach i spójność przy 1440 i 390 px).
