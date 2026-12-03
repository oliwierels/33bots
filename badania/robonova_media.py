"""Pobranie zdjęć i filmów z mapy robonova.pl (materiał tej samej ekipy) do użycia na robonova.de."""
import os, re, sys, urllib.request
cel = sys.argv[1]; os.makedirs(cel, exist_ok=True)
mapa = urllib.request.urlopen(urllib.request.Request('https://robonova.pl/sitemap.xml', headers={'User-Agent': 'Mozilla/5.0'}), timeout=30).read().decode()
adresy = sorted(set(re.findall(r'https://robonova\.pl/media/[^<\s]+', mapa)))
raport = []
for a in adresy:
    try:
        d = urllib.request.urlopen(urllib.request.Request(a, headers={'User-Agent': 'Mozilla/5.0'}), timeout=120).read()
        if len(d) > 25_000_000: raport.append(f'{a} POMINIĘTO {len(d)}'); continue
        open(os.path.join(cel, a.rsplit('/', 1)[1]), 'wb').write(d); raport.append(f'{a} {len(d)}')
    except Exception as e:
        raport.append(f'{a} BŁĄD {e}')
open(os.path.join(cel, 'raport.txt'), 'w').write('\n'.join(raport))
print('\n'.join(raport))
