#!/usr/bin/env python3
"""SEO-Prüfung der gebauten Seite (site/): liest nur, ändert nichts.

Prüft je Seite: Titel und Beschreibung (Länge, doppelt), genau ein h1, canonical = eigene Adresse, robots,
JSON-LD gültig und FAQ-Fragen sichtbar, interne Links und Anker vorhanden, Bilder mit alt, Wortzahl.
Über alle Seiten: Sitemap = indexierbare Seiten, Ähnlichkeit der Texte (Wort-Shingles, Jaccard).
"""
import html
import json
import re
import sys
from pathlib import Path
from urllib.parse import urlparse

SITE = Path(__file__).resolve().parent.parent / "site"
DOMAIN = "https://novarobots.de"
fehler, hinweise = [], []


def text_von(h):
    h = re.sub(r"<(script|style|svg)[^>]*>.*?</\1>", " ", h, flags=re.S)
    h = re.sub(r"<header.*?</header>|<footer.*?</footer>", " ", h, flags=re.S)
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", h))).strip()


seiten = {}
for f in sorted(SITE.rglob("*.html")):
    if ".taste-skill" in f.parts:
        continue
    rel = "/" + str(f.relative_to(SITE)).replace("index.html", "")
    seiten[rel] = f.read_text(encoding="utf-8")

titel, beschr, texte = {}, {}, {}
for pfad, h in seiten.items():
    t = html.unescape(re.search(r"<title>(.*?)</title>", h).group(1))
    d = html.unescape(re.search(r'<meta name="description" content="([^"]*)"', h).group(1))
    robots = re.search(r'<meta name="robots" content="([^"]*)"', h).group(1)
    canon = re.search(r'<link rel="canonical" href="([^"]*)"', h).group(1)
    index = "noindex" not in robots
    if pfad != "/404.html" and canon != DOMAIN + pfad:
        fehler.append(f"{pfad}: canonical {canon}")
    if len(re.findall(r"<h1\b", h)) != 1:
        fehler.append(f"{pfad}: h1 nicht genau einmal")
    if index:
        if not 30 <= len(t) <= 62: hinweise.append(f"{pfad}: Titel {len(t)} Zeichen")
        if not 110 <= len(d) <= 160: hinweise.append(f"{pfad}: Beschreibung {len(d)} Zeichen")
        if t in titel: fehler.append(f"{pfad}: Titel doppelt mit {titel[t]}")
        if d in beschr: fehler.append(f"{pfad}: Beschreibung doppelt mit {beschr[d]}")
        titel[t], beschr[d] = pfad, pfad
    for m in re.finditer(r'<script type="application/ld\+json">(.*?)</script>', h, re.S):
        try:
            ld = json.loads(m.group(1))
        except Exception as e:
            fehler.append(f"{pfad}: JSON-LD ungültig: {e}")
            continue
        for g in ld.get("@graph", []):
            if g.get("@type") == "FAQPage":
                for q in g["mainEntity"]:
                    if html.escape(q["name"]) not in h and q["name"] not in h:
                        fehler.append(f"{pfad}: FAQ-Frage im JSON-LD nicht sichtbar: {q['name']}")
    for img in re.findall(r"<img\b[^>]*>", h):
        if 'alt="' not in img:
            fehler.append(f"{pfad}: Bild ohne alt")
    ids = set(re.findall(r'\bid="([^"]+)"', h))
    for href in re.findall(r'href="([^"]+)"', h):
        if href.startswith(("mailto:", "http://", "https://", "tel:")):
            if href.startswith(DOMAIN):
                href = href[len(DOMAIN):]
            else:
                continue
        u = urlparse(href)
        if not u.path and u.fragment:
            if u.fragment not in ids:
                fehler.append(f"{pfad}: Anker #{u.fragment} fehlt")
            continue
        ziel = u.path if u.path.endswith((".html", ".xml", ".txt", ".svg", ".ico", ".png", ".jpg", ".webp", ".mp4", ".css", ".js", ".woff2")) else u.path.rstrip("/") + "/"
        if ziel.startswith("/assets/") or ziel.endswith((".svg", ".ico", ".png", ".css", ".js", ".woff2", ".jpg")):
            if not (SITE / ziel.lstrip("/")).exists():
                fehler.append(f"{pfad}: Datei fehlt {ziel}")
            continue
        if ziel not in seiten:
            fehler.append(f"{pfad}: Link ins Leere {href}")
        elif u.fragment and f'id="{u.fragment}"' not in seiten[ziel]:
            fehler.append(f"{pfad}: Anker {href} fehlt auf der Zielseite")
    texte[pfad] = (index, text_von(h))

# Sitemap
sm = (SITE / "sitemap.xml").read_text(encoding="utf-8")
locs = set(re.findall(r"<loc>(.*?)</loc>", sm))
for pfad, (index, _) in texte.items():
    url = DOMAIN + pfad
    if index and pfad != "/404.html" and url not in locs:
        fehler.append(f"{pfad}: indexierbar, aber nicht in der Sitemap")
    if not index and url in locs:
        fehler.append(f"{pfad}: noindex, aber in der Sitemap")

# Ähnlichkeit: 5-Wort-Shingles ohne die gemeinsamen Blöcke (Formular, Schluss)
def shingles(t, n=5):
    w = re.findall(r"\w+", t.lower())
    return {" ".join(w[i:i + n]) for i in range(len(w) - n)}

gemeinsam = None
idx = {p: shingles(t) for p, (i, t) in texte.items() if i}
for s in idx.values():
    gemeinsam = s if gemeinsam is None else gemeinsam & s
paare = []
liste = sorted(idx)
for i, a in enumerate(liste):
    for b in liste[i + 1:]:
        A, B = idx[a] - gemeinsam, idx[b] - gemeinsam
        j = len(A & B) / max(1, len(A | B))
        paare.append((j, a, b))
paare.sort(reverse=True)

print("Seiten:", len(seiten), " indexierbar:", sum(1 for i, _ in texte.values() if i))
print("\nWortzahl (Hauptinhalt ohne Kopf und Fuß):")
for p, (i, t) in texte.items():
    print(f"  {len(t.split()):5d}  {'index  ' if i else 'noindex'}  {p}")
print("\nÄhnlichste Seitenpaare (Jaccard der 5-Wort-Shingles, ohne gemeinsame Blöcke):")
for j, a, b in paare[:6]:
    print(f"  {j:.3f}  {a}  ~  {b}")
print("\nFEHLER:" if fehler else "\nFEHLER: keine")
for f in fehler: print("  -", f)
print("HINWEISE:" if hinweise else "HINWEISE: keine")
for h in hinweise: print("  -", h)
sys.exit(1 if fehler else 0)
