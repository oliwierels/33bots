# novarobots.de

Statyczna strona NovaRobots: wynajem humanoidalnego robota Unitree G1 z operatorem na eventy w Niemczech.
Strona ma 19 adresów, w tym 15 indeksowanych i 4 z noindex. Każdy tekst jest napisany od zera po niemiecku i opiera się tylko na potwierdzonych faktach. Wygląd i układ powstały w zestawie design-taste-frontend, a strona główna przeszła końcową bramkę jakości (`GATE: PASS`).

## Struktura

| Ścieżka | Co to jest |
|---|---|
| `seiten/*.html` | Treść każdej strony. Na górze jest nagłówek `<!--meta {json}-->`: title, description, FAQ, zdjęcia, okruszki. |
| `build.py` | Generator. Wspólne elementy (head, nawigacja, formularz, stopka, JSON-LD, sitemap) są tylko tutaj. |
| `site.css` | Fonty, paleta i CSS strony (to, czego nie ma w kicie). |
| `kit/` | Nienaruszone pliki kitu, z których korzystają strony. |
| `fonts/` | Newsreader i Hanken Grotesk (OFL), hostowane lokalnie, bez Google Fonts. |
| `medien/` | Zdjęcia (webp oraz wersje -480) i wideo z naszych realizacji, a także logo. |
| `statisch/` | `.htaccess`, `robots.txt` i favicony. |
| `site/` | **Gotowa strona do wgrania na serwer** (wynik `python3 build.py`). |
| `lastmod.json` | Data zmiany każdej strony. Zmienia się tylko wtedy, gdy zmieni się treść. |
| `werkzeuge/` | Skrypty: ikony i testy wszystkich podstron. |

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
| `/referenzen/`, `/ablauf/`, `/ueber-uns/`, `/kontakt/` | zaufanie, planowanie, kontakt |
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

## Druga fala (nie publikować na start)

- Strony miast: Berlin, Hamburg, München, Dresden, potem Frankfurt, Köln, Düsseldorf. Każda tylko z prawdziwą treścią lokalną: realizacja w tym mieście albo terminy targów potwierdzone u organizatora. Bez szablonu z podmienioną nazwą miasta, bo to zabiło 33bots.de.
- Artykuł „Weihnachtsfeier Ideen Firma” (1.000 wyszukiwań/mies.): publikacja najpóźniej w lipcu i sierpniu 2027.
- Artykuł „Messestand Ideen” przed sezonem targowym (listopad–grudzień i czerwiec–lipiec).

## Czego strona świadomie nie robi

- Brak ciasteczek, trackingu i zasobów z cudzych serwerów (fonty, wideo i zdjęcia są lokalne), więc nie potrzebuje bannera cookies.
- Brak hreflang do 33bots i robonova, bo nie ma linków zwrotnych.
- Brak numeru telefonu, bo nie podałeś numeru dla DE.
- Brak opinii, ocen i liczb, których nie da się potwierdzić. Każda liczba na stronie pochodzi z naszych realizacji albo ze źródła podanego w tekście.

## Testy

- Strona główna: `node <skill>/scripts/gate.mjs site/index.html` → `GATE: PASS`. Jeden zatwierdzony wyjątek: test hero-lines wypełnia h1 do 45 znaków, a prawdziwy h1 ma 36 znaków i 3 linie (`.taste-skill/waivers.json`).
- Podstrony: `werkzeuge/pruefe_seiten.sh` (układ w 5 rozmiarach i spójność przy 1440 i 390 px).
