#!/usr/bin/env python3
"""Prüfung der gebauten Website (site/): SEO-Grundlagen, strukturierte Daten = sichtbarer Inhalt,
interne Links, Bilder, Ähnlichkeit zwischen Seiten, verbotene Formulierungen."""
import html
import json
import os
import re
import sys
from itertools import combinations

SITE = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'site')
DOMAIN = json.load(open(os.path.join(SITE, '..', 'config.json')))['domain']
fehler, hinweise = [], []


def text(h):
    h = re.sub(r'<script.*?</script>|<style.*?</style>', '', h, flags=re.S)
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', h))).strip()


seiten = {}
for wurzel, _, dateien in os.walk(SITE):
    for d in dateien:
        if d.endswith('.html'):
            p = os.path.join(wurzel, d)
            rel = '/' + os.path.relpath(p, SITE).replace('index.html', '')
            seiten[rel] = open(p, encoding='utf-8').read()

titel, beschr, inhalte = {}, {}, {}
for rel, h in sorted(seiten.items()):
    index = 'noindex' not in (re.search(r'name="robots" content="([^"]+)"', h) or [0, ''])[1]
    t = html.unescape(re.search(r'<title>(.*?)</title>', h).group(1))
    m = html.unescape(re.search(r'name="description" content="([^"]*)"', h).group(1))
    if index:
        titel.setdefault(t, []).append(rel); beschr.setdefault(m, []).append(rel)
        if len(t) > 62: fehler.append(f'{rel}: Titel zu lang ({len(t)}): {t}')
        if not 110 <= len(m) <= 160: fehler.append(f'{rel}: Beschreibung {len(m)} Zeichen')
    h1 = re.findall(r'<h1\b', h)
    if len(h1) != 1: fehler.append(f'{rel}: {len(h1)} × h1')
    kan = re.search(r'rel="canonical" href="([^"]+)"', h).group(1)
    if rel not in ('/404.html',) and kan != DOMAIN + rel: fehler.append(f'{rel}: canonical {kan}')
    # JSON-LD
    for blk in re.findall(r'<script type="application/ld\+json">(.*?)</script>', h, re.S):
        try:
            ld = json.loads(blk)
        except Exception as e:
            fehler.append(f'{rel}: JSON-LD ungültig {e}'); continue
        sichtbar = text(re.search(r'<main.*?</main>', h, re.S).group(0))
        for g in ld.get('@graph', []):
            if g['@type'] == 'FAQPage':
                for q in g['mainEntity']:
                    if q['name'] not in sichtbar: fehler.append(f'{rel}: FAQ-Frage nicht sichtbar: {q["name"]}')
                    if q['acceptedAnswer']['text'][:80] not in sichtbar: fehler.append(f'{rel}: FAQ-Antwort nicht sichtbar')
            if g['@type'] == 'Service':
                if '2.500 €' not in sichtbar: fehler.append(f'{rel}: Preis im Service-Schema, aber nicht sichtbar')
    # interne Links
    for href in set(re.findall(r'href="(/[^"#?]*)', h)):
        ziel = os.path.join(SITE, href.lstrip('/'))
        if not (os.path.isfile(ziel) or os.path.isfile(os.path.join(ziel, 'index.html'))):
            fehler.append(f'{rel}: toter Link {href}')
    for src in set(re.findall(r'(?:src|poster)="(/[^"]+)"', h)):
        if not os.path.isfile(os.path.join(SITE, src.split('?')[0].lstrip('/'))): fehler.append(f'{rel}: fehlende Datei {src}')
    for img in re.findall(r'<img\b[^>]*>', h):
        if 'alt="' not in img or 'width="' not in img: fehler.append(f'{rel}: Bild ohne alt/width: {img[:80]}')
    sichtbar = text(re.search(r'<main.*?</main>', h, re.S).group(0))
    if index: inhalte[rel] = sichtbar
    # Formulierungen
    for wort in ['kostenlos', 'gratis', 'Kostüm', 'Outfit', 'unvergesslich', 'nahtlos', 'revolutionär', 'Gamechanger']:
        if re.search(wort, sichtbar, re.I): fehler.append(f'{rel}: verbotenes Wort „{wort}“')
    if re.search(r'Roboter[^.]{0,60}(überreicht|übergibt)', sichtbar): fehler.append(f'{rel}: Roboter übergibt etwas (B11)')
    if '—' in sichtbar: hinweise.append(f'{rel}: Geviertstrich ({sichtbar.count("—")}×)')
    if '[' in sichtbar and index: fehler.append(f'{rel}: Platzhalter auf indexierbarer Seite')
    if index: hinweise.append(f'{rel}: {len(sichtbar.split())} Wörter')

for t, r in titel.items():
    if len(r) > 1: fehler.append(f'doppelter Titel {r}')
for m, r in beschr.items():
    if len(r) > 1: fehler.append(f'doppelte Beschreibung {r}')


def schindeln(s):
    w = re.findall(r'\w+', s.lower())
    return {' '.join(w[i:i + 5]) for i in range(len(w) - 4)}


sch = {r: schindeln(t) for r, t in inhalte.items()}
paare = []
for a, b in combinations(sch, 2):
    j = len(sch[a] & sch[b]) / max(1, len(sch[a] | sch[b]))
    paare.append((round(j, 3), a, b))
paare.sort(reverse=True)
hinweise.append('ähnlichste Paare (Jaccard, 5-Wort-Schindeln): ' + ', '.join(f'{j} {a}~{b}' for j, a, b in paare[:5]))
if paare and paare[0][0] >= 0.35: fehler.append(f'Seiten zu ähnlich: {paare[0]}')

print('\n'.join(hinweise))
print(f'\nFEHLER ({len(fehler)}):' if fehler else '\nKeine Fehler.')
print('\n'.join(fehler))
sys.exit(1 if fehler else 0)
