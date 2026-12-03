# robonova.de

Statyczna strona marki Robonova na rynek niemiecki: wynajem humanoidalnego robota Unitree G1 z operatorem.

## Budowa i kontrola

```bash
python3 build.py                 # buduje site/ z inhalt/*.html, assets/, statisch/ i config.json
python3 werkzeuge/pruefung.py    # audyt: tytuły, opisy, H1, canonical, FAQ = dane strukturalne, linki, podobieństwo stron, zakazane słowa
```

- Teksty stron: `inhalt/*.html`. Nagłówek JSON (`<!--meta ... -->`) zawiera tytuł, opis, H1, hero i FAQ, a pod nim jest treść strony.
- Elementy wspólne generuje `build.py`: tabela cen, przebieg, kafelki okazji, referencje, galeria, filmy i formularz.
- Dane strukturalne (Organization, WebPage, BreadcrumbList, Service z ceną, FAQPage, VideoObject) powstają z tych samych danych, które są widoczne na stronie.
- `lastmod` w mapie strony zmienia się tylko wtedy, gdy zmieni się widoczna treść danej strony (`werkzeuge/lastmod.json`).
- Strona nie ładuje nic z zewnątrz. Fonty, zdjęcia i filmy są na własnym serwerze. Nie ma cookies ani analityki, dlatego baner cookies nie jest potrzebny.

## Strony (15 w indeksie)

| Adres | Fraza główna |
|---|---|
| `/` | humanoiden Roboter mieten |
| `/preise/` | Roboter mieten Kosten / Preis |
| `/unitree-g1-mieten/` | Unitree G1 mieten |
| `/messeroboter-mieten/` | Messeroboter mieten |
| `/roboter-firmenfeier/` | Roboter Firmenfeier |
| `/roboter-weihnachtsfeier/` | Roboter Weihnachtsfeier |
| `/roboter-gala/` | Roboter Gala / Preisverleihung |
| `/roboter-konferenz/` | Roboter Konferenz / Kongress |
| `/roboter-hochzeit/` | Roboter Hochzeit |
| `/roboter-eroeffnung/` | Roboter Eröffnung / Promotion |
| `/roboter-fuer-eventagenturen/` | Roboter für Eventagenturen |
| `/referenzen/` | Referenzen, wideo |
| `/ablauf-und-technik/` | przebieg i rider techniczny |
| `/ueber-uns/`, `/kontakt/` | strony firmowe |

`/impressum/`, `/datenschutz/` i `404.html` mają `noindex`.

Celowo nie ma stron miast, bloga ani setek podstron. 33bots.de dostało karę za masowy start. Nowe strony dokładamy dopiero wtedy, gdy Google zaindeksuje te.

## Przed uruchomieniem (obowiązkowo)

1. **Domena robonova.de jest zajęta.** 2.12.2026 domena miała status „connect” w DENIC (ostatnia zmiana 15.04.2026), serwery nazw `ns1/ns2.gofruits.co` i przekierowanie na stronę parkingową. Trzeba ją odkupić. Jeśli adres będzie inny, zmień `domain` w `config.json` oraz adres w `statisch/.htaccess`.
2. **Dane firmy do Impressum i polityki prywatności:** pola w `config.json` → `firma` (nazwa, forma prawna, adres, osoba reprezentująca, rejestr, VAT-UE, hosting). Wypełnione jest tylko NIP 7142069608 ze stopki robonova.pl. Brakujące pola są zaznaczone na żółto na stronach prawnych i w stopce.
3. **Skrzynka `kontakt@robonova.de`** musi działać przed startem (albo zmień `email` w `config.json`).
4. **Formularz:** domyślnie wysyła na Formspree `mnjwvray`, czyli do skrzynki 33bots. Jeśli Robonova ma dostawać zgłoszenia osobno, załóż nowy formularz i zmień `form_endpoint`. W polityce prywatności uzupełnij podstawę przekazania danych do USA (DPF albo standardowe klauzule umowne).
5. **Ceny:** strona podaje ceny 33bots.de na rynek niemiecki: od 2 500 € netto za dzień, od 2 dni −15% za każdy dzień, krótki występ poniżej ceny dziennej, pies-robot 850 €. Dojazd jest wliczony w cenę oferty, a jej wysokość zależy od miejsca. Jeśli Robonova ma inne ceny, zmień `config.json` i teksty w `inhalt/`.
6. **Hosting:** wgraj zawartość `site/` (razem z `.htaccess`) do katalogu domeny. Wystarczy ten sam serwer DirectAdmin co 33bots.
7. **hreflang:** robonova.de wskazuje na odpowiedniki na robonova.pl. Żeby Google to uwzględnił, robonova.pl musi linkować z powrotem (`<link rel="alternate" hreflang="de" href="https://robonova.de/...">` na odpowiednich stronach).

## Po uruchomieniu

1. Search Console: usługa domenowa robonova.de (weryfikacja przez DNS), prześlij `sitemap.xml`, zgłoś do indeksowania stronę główną i 5–9 stron ofert.
2. Bing Webmaster Tools: dodaj domenę i mapę strony.
3. Linki z zewnątrz: LinkedIn, niemieckie portale eventowe, katalogi wystawców, partnerzy i agencje.
4. **Nie** ustawiaj przekierowań z 33bots.de na robonova.de i nie kopiuj tekstów z 33bots.de. Teksty Robonovy są napisane od zera.

## Materiały

- Zdjęcia i filmy pochodzą z prawdziwych realizacji zespołu: z robonova.pl i z 33bots.
- Część filmów (pokaz tańca, powitanie, interakcja, ruch, branding) pokazuje logo 33bots na piersi robota. Podpisy mówią to wprost („Partnermarke 33bots”). Docelowo warto je zastąpić nagraniami z logo Robonovy.
- Unitree i G1 to znaki towarowe Unitree Robotics. Strona mówi wprost, że Robonova jest niezależnym wynajmującym.
