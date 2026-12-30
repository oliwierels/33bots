#!/usr/bin/env python3
"""NovaRobots: statischer Seitengenerator.

Quelle:   seiten/*.html  (Kopf <!--meta {json}--> und darunter der Inhalt von <main>)
Ausgabe:  site/          (das, was auf den Server kommt)

Gemeinsame Teile (Kopf, Navigation, Anfrageformular, Schluss und Fußzeile, JSON-LD, Sitemap) entstehen
hier, damit sie auf allen Seiten gleich sind. Jeder Seitentext steht nur in seiner eigenen Datei.

Platzhalter im Seiteninhalt:
  <img data-img="name" data-subject="..." alt="..." ...>   Bild aus assets/img (srcset, Maße, data-source)
  <video data-video="name" ...></video>                    Video aus assets/video (mp4 + Poster)
  <!--faq-->                                               Fragenblock aus meta.faq (gleich dem FAQPage-JSON-LD)
  <!--anfrage-->                                           Anfrageformular (#anfrage)
  {{preis.tag}} {{preis.2}} {{preis.3}} {{preis.4}} {{preis.tag2}} {{preis.hund}} {{email}} {{antwort}} {{firma.x}}
"""
import hashlib
import html
import json
import re
import shutil
import subprocess
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SEITEN = ROOT / "seiten"
STATISCH = ROOT / "statisch"
MEDIEN = ROOT / "medien"          # fertige Bilder und Videos (webp, mp4)
KIT = ROOT / "kit"                # die Dateien des design-taste-frontend-Kits, die die Seiten laden (nicht verändern)
OUT = ROOT / "site"
LASTMOD = ROOT / "lastmod.json"

CFG = json.loads((ROOT / "config.json").read_text(encoding="utf-8"))
DOMAIN = CFG["domain"].rstrip("/")
BRAND = CFG["brand"]
HEUTE = date.today().isoformat()

# Dateien des Kits, die die Seiten laden (Pfade wie im Kit, damit die Prüfung kit-edited sie vergleichen kann)
KIT_DATEIEN = [
    # seit dem Erscheinungsbild v3 (Dezember 2026) nur noch das Verhalten des Kits: Menü, Formular, Fragen.
    # Alle Stile kommen aus nova.css.
    "system.js",
]

WARNUNGEN = []


def warn(msg):
    WARNUNGEN.append(msg)


def euro(n):
    return f"{n:,.0f}".replace(",", ".") + " €"


P = CFG["preise"]
A = CFG["anfahrt"]
TAG = P["tag"]
ANTEIL = {int(k): v for k, v in P["anteil_stunden"].items()}
ENTFERNUNGEN = json.loads((ROOT / "entfernungen.json").read_text(encoding="utf-8"))
STAEDTE = sorted(((st, max(10, int(round(v["km"] / 10.0) * 10))) for st, v in ENTFERNUNGEN.items() if v["km"] is not None),
                 key=lambda x: x[0].replace("Ü", "U").replace("ü", "u").replace("Ö", "O").replace("ö", "o").replace("ß", "ss"))
KM = dict(STAEDTE)
LAENDER = {}
for _st, _km in STAEDTE:
    LAENDER.setdefault(ENTFERNUNGEN[_st].get("land", "Weitere Städte"), []).append((_st, _km))
LAENDER = dict(sorted(LAENDER.items(), key=lambda x: x[0].replace("Ü", "U")))


def preis(stunden, tage, km=None):
    """Zwilling von rechner.js (preis). build.py prüft beide gegeneinander (pruefe_rechner)."""
    import math
    pro_tag = TAG * ANTEIL[stunden]
    if pro_tag < P["minimum"]:
        pro_tag = P["minimum"]
    pro_tag = math.ceil(pro_tag / 100) * 100
    auftritt = pro_tag * tage
    rabatt = round(auftritt * P["rabatt_mehrtage"] + 1e-9) if tage >= 2 else 0
    anfahrt = nacht = 0
    if km is not None:
        strecke = km * 2 * A["satz_km"]
        if km > A["schwelle_km"]:
            anfahrt, nacht = strecke, A["uebernachtung"] * tage
        else:
            anfahrt = strecke * tage
    reise = anfahrt + nacht
    vorher = auftritt - rabatt + reise
    if reise > A["limit"] * vorher:
        reise = round(reise / A["limit"]) - (auftritt - rabatt)
    reise = math.ceil(reise / 10 - 1e-9) * 10 if reise > 0 else 0
    summe = math.ceil((auftritt - rabatt + reise) / 10 - 1e-9) * 10
    return {"proTag": pro_tag, "auftritt": auftritt, "rabatt": rabatt, "reise": reise, "summe": summe}


def euro(n):
    if abs(n - round(n)) > 1e-9:
        return f"{n:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".") + " €"
    return f"{n:,.0f}".replace(",", ".") + " €"


UST = 1 + P["ust"]
ERSATZ = {
    "{{preis.ab}}": euro(preis(2, 1)["summe"]),
    "{{preis.4h}}": euro(preis(4, 1)["summe"]),
    "{{preis.tag}}": euro(preis(8, 1)["summe"]),
    "{{preis.tag2}}": euro(preis(8, 2)["summe"] / 2),
    "{{preis.2}}": euro(preis(8, 2)["summe"]),
    "{{preis.3}}": euro(preis(8, 3)["summe"]),
    "{{preis.4}}": euro(preis(8, 4)["summe"]),
    "{{preis.5}}": euro(preis(8, 5)["summe"]),
    "{{preis.hund}}": euro(P["roboterhund"]),
    "{{brutto.ab}}": euro(preis(2, 1)["summe"] * UST),
    "{{brutto.4h}}": euro(preis(4, 1)["summe"] * UST),
    "{{brutto.tag}}": euro(preis(8, 1)["summe"] * UST),
    "{{anfahrt.satz}}": f'{A["satz_km"]:.2f}'.replace(".", ",") + " €",
    "{{anfahrt.nacht}}": euro(A["uebernachtung"]),
    "{{anfahrt.schwelle}}": f'{A["schwelle_km"]} km',
    "{{staedte.anzahl}}": str(len(STAEDTE)),
    "{{email}}": CFG["email"],
    "{{formular}}": CFG["form_endpoint"],
    "{{antwort}}": CFG["antwort"],
    "{{brand}}": BRAND,
}


def beispiele(text):
    """{{beispiel:Stadt:Stunden:Tage}} -> Gesamtpreis, {{reise:Stadt:Stunden:Tage}} -> Anfahrt, {{km:Stadt}} -> km."""
    def f(m):
        art, teile = m.group(1), m.group(2).split(":")
        if art == "km":
            return f"{KM[teile[0]]} km"
        r = preis(int(teile[1]), int(teile[2]), KM[teile[0]])
        return euro(r["summe"] if art == "beispiel" else r["reise"])
    return re.sub(r"\{\{(beispiel|reise|km):([^}]+)\}\}", f, text)


SCHNELLWAHL = ['Berlin', 'Hamburg', 'München', 'Köln', 'Frankfurt am Main', 'Leipzig', 'Stuttgart', 'Dresden']


def rechner_html():
    opt_tage = "".join(f'<option value="{n}">{n} {"Tag" if n == 1 else "Tage"}</option>' for n in range(1, 8))
    opt_stadt = "".join(f'<optgroup label="{html.escape(land)}">' + "".join(f'<option value="{km}">{html.escape(st)}</option>' for st, km in liste) + '</optgroup>'
                        for land, liste in LAENDER.items())
    daten = json.dumps({"tag": TAG, "minimum": P["minimum"], "anteil": {str(k): v for k, v in ANTEIL.items()},
                        "rabatt": P["rabatt_mehrtage"], "satzKm": A["satz_km"], "uebernachtung": A["uebernachtung"],
                        "schwelle": A["schwelle_km"], "limit": A["limit"]})
    start = preis(8, 1)
    knoepfe = "".join(f'<button type="button" class="rechner__stadt" data-stadt="{html.escape(st)}" aria-pressed="false">{html.escape(st)}</button>'
                      for st in SCHNELLWAHL if st in KM)
    return f'''<section class="section" id="rechner" style="--hm: 2" aria-labelledby="rechner-h">
    <div class="wrap grid grid--top">
      <div class="span-5 stack-5">
        <div class="section-head">
          <h2 id="rechner-h">Preisrechner mit Anfahrt</h2>
          <p>Wählen Sie Tage, Dauer und Stadt. Der Rechner zeigt sofort einen Richtpreis (netto).</p>
        </div>
        <div class="form rechner" role="group" aria-label="Angaben für den Richtpreis">
          <div class="field"><label for="r-tage">Tage</label><select id="r-tage">{opt_tage}</select></div>
          <div class="field"><label for="r-dauer">Dauer pro Tag</label><select id="r-dauer"><option value="2">2 Stunden</option><option value="4">4 Stunden</option><option value="8" selected>8 Stunden</option></select></div>
          <div class="field field--full"><label for="r-stadt">Stadt der Veranstaltung</label><select id="r-stadt"><option value="">Stadt wählen</option>{opt_stadt}<option value="andere">Andere Stadt</option></select></div>
        </div>
        <div class="rechner__schnell" role="group" aria-labelledby="r-schnell-h"><p class="t-label" id="r-schnell-h">Schnellwahl</p>{knoepfe}</div>
        <p class="t-small rechner__klein">Richtpreis ohne Umsatzsteuer, mit Operator, Branding und Haftpflichtversicherung. Die Anfahrt berechnen wir nach Straßenkilometern ab unserem Standort: {ERSATZ["{{anfahrt.satz}}"]} pro gefahrenem Kilometer, Hin- und Rückweg. Ab {ERSATZ["{{anfahrt.schwelle}}"]} einfacher Strecke fährt das Team nur einmal an und übernachtet vor Ort, dafür kommen {ERSATZ["{{anfahrt.nacht}}"]} pro Tag dazu.</p>
      </div>
      <div class="rechner__rechts span-6 start-7">
      <div class="panel rechner__ergebnis" aria-live="polite">
        <p class="t-label">Richtpreis</p>
        <p class="rechner__summe" id="r-summe">ab {euro(start["summe"])}</p>
        <ul class="rows rows--spec" id="r-zeilen"><li><span class="rows__name">Auftritt, 8 Stunden</span><span class="rows__value">{euro(start["auftritt"])}</span></li></ul>
        <p class="t-small" id="r-hinweis">Wählen Sie eine Stadt, um die Anfahrt einzurechnen.</p>
        <p><a class="btn btn--secondary" href="#anfrage" id="r-uebernehmen">Preis in die Anfrage übernehmen</a></p>
      </div>
      <figure class="rechner-photo"><img data-img="messe-rekord-group" alt="Nahaufnahme des Unitree G1 mit Brustplatte in einer abgedunkelten Messehalle" data-subject="der Unitree G1 aus der Nähe" sizes="(min-width: 1024px) 640px, (max-width: 639px) 600px, 100vw" style="--pos: 50% 22%"></figure>
      </div>
    </div>
    <script type="application/json" id="rechner-daten">{daten}</script>
  </section>'''


def pruefe_rechner():
    """Rechnet alle Städte, Dauern und Tage mit rechner.js (Node) und vergleicht mit preis()."""
    faelle = [(h, t, km) for h in (2, 4, 8) for t in range(1, 8) for km in [None] + sorted(set(KM.values()))]
    js = ("const {preis}=require(%s);const D=%s;const F=%s;console.log(JSON.stringify(F.map(([h,t,km])=>preis(Object.assign({stunden:h,tage:t,km:km},D)).summe)))"
          % (json.dumps(str(ROOT / "rechner.js")),
             json.dumps({"tag": TAG, "minimum": P["minimum"], "anteil": {str(k): v for k, v in ANTEIL.items()},
                         "rabatt": P["rabatt_mehrtage"], "satzKm": A["satz_km"], "uebernachtung": A["uebernachtung"],
                         "schwelle": A["schwelle_km"], "limit": A["limit"]}),
             json.dumps(faelle)))
    try:
        out = json.loads(subprocess.run(["node", "-e", js], capture_output=True, text=True, check=True).stdout)
    except Exception as e:
        warn(f"Rechner-Prüfung nicht gelaufen: {e}")
        return
    falsch = [(f, o, preis(*f)["summe"]) for f, o in zip(faelle, out) if o != preis(*f)["summe"]]
    if falsch:
        warn(f"rechner.js und build.py rechnen verschieden: {falsch[:5]}")
    else:
        print(f"Rechner geprüft: {len(faelle)} Fälle, JS und Python gleich.")


for k, v in CFG["firma"].items():
    ERSATZ["{{firma.%s}}" % k] = v


# ------------------------------------------------------------------ Navigation und Fußzeile

NAV = [
    ("anlaesse", "Anlässe", "/#anlaesse", [
        ("Messe", "/messeroboter-mieten/", "Besucher an den Stand holen"),
        ("Firmenfeier", "/roboter-firmenfeier/", "Sommerfest, Jubiläum, Teamtag"),
        ("Weihnachtsfeier", "/roboter-weihnachtsfeier/", "Empfang, Bühne, Tanzfläche"),
        ("Konferenz und Gala", "/roboter-moderator/", "Ansagen und Siegerverkündung"),
        ("Hochzeit", "/roboter-hochzeit/", "Empfang, Fotos, Tanzfläche"),
        ("Roboter-Show", "/roboter-show/", "Choreografie auf der Bühne"),
    ]),
    ("g1", "Unitree G1", "/unitree-g1-mieten/", None),
    ("preise", "Preise", "/preise/", None),
    ("ablauf", "Ablauf", "/ablauf/", None),
    ("referenzen", "Referenzen", "/referenzen/", None),
]

FUSS_SPALTEN = [
    ("Anlässe", [(t, u) for t, u, _ in NAV[0][3]]),
    ("Roboter", [("Unitree G1 mieten", "/unitree-g1-mieten/"), ("Preise", "/preise/"), ("Ablauf und Technik", "/ablauf/")]),
    ("Städte", [("Berlin", "/roboter-mieten-berlin/"), ("München", "/roboter-mieten-muenchen/"), ("Frankfurt am Main", "/roboter-mieten-frankfurt/")]),
    ("Unternehmen", [("Referenzen", "/referenzen/"), ("Über uns", "/ueber-uns/"), ("Magazin", "/magazin/"), ("Partnerprogramm", "/partner/"), ("Kontakt", "/kontakt/")]),
]

PFEIL = ('<svg class="m-arrow" viewBox="0 0 12 12" aria-hidden="true"><path class="m-arrow__stem" d="M1 6h8"/>'
         '<path class="m-arrow__head" d="M4.5 2.5 8 6l-3.5 3.5"/></svg>')
CHEV = ('<svg class="chev" viewBox="0 0 12 12" aria-hidden="true"><path d="M3 4.5l3 3 3-3" fill="none" '
        'stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg>')
HAUPTAKTION = "Termin anfragen"


def css_klein(quelle, ziel):
    """CSS ohne Kommentare und überflüssige Leerzeichen (Leerzeichen vor ':' bleiben, sie gehören zu Selektoren)."""
    t = Path(quelle).read_text(encoding="utf-8")
    t = re.sub(r"/\*.*?\*/", "", t, flags=re.S)
    t = re.sub(r"\s+", " ", t)
    t = re.sub(r"\s*([{};,>])\s*", r"\1", t)
    t = t.replace(";}", "}")
    Path(ziel).write_text(t.strip() + "\n", encoding="utf-8")


def logo_html(uid):
    """Wortmarke mit Stern: NOVA in Tinte, ROBOTS in Grau, der Stern in der Akzentfarbe."""
    return (f'<a class="nav__logo" href="/" aria-label="{BRAND}, zur Startseite">'
            '<svg class="nv-mark" viewBox="0 0 32 32" aria-hidden="true">'
            '<path d="M16 2.5c1 7.2 3 11.1 13.5 13.5C19 18.4 17 22.3 16 29.5 15 22.3 13 18.4 2.5 16 13 13.6 15 9.7 16 2.5z" fill="currentColor"/></svg>'
            '<span>Nova<b>Robots</b></span></a>')


A11Y_KNOPF = ('<button class="nv-a11y-btn" type="button" aria-label="Barrierefreiheit: Schrift, Kontrast und Bewegung einstellen" '
              'aria-expanded="false" aria-controls="nv-a11y"><svg viewBox="0 0 24 24" aria-hidden="true" fill="currentColor">'
              '<circle cx="12" cy="4.2" r="2.2"/><path d="M4 7.6c2.7.8 5.3 1.2 8 1.2s5.3-.4 8-1.2l.5 1.9c-2.2.7-4.4 1.1-6.6 1.3V14l2.2 7.4-1.9.6L12 15.3 9.8 22l-1.9-.6L10.1 14v-3.2C7.9 10.6 5.7 10.2 3.5 9.5z"/></svg></button>')


def nav_html(aktiv):
    teile = []
    for key, wort, url, menu in NAV:
        cur = ' aria-current="page"' if key == aktiv else ""
        if menu:
            spalten = []
            for i in range(0, len(menu), 3):
                links = "".join(
                    f'<a href="{u}">{html.escape(t)}<span>{html.escape(z)}</span></a>' for t, u, z in menu[i:i + 3])
                gruppe = "Firmen und Messen" if i == 0 else "Feiern und Bühne"
                spalten.append(f'<div class="menu-col span-3"><p class="t-label">{gruppe}</p>{links}</div>')
            teile.append(
                f'<div class="nav__item"><a class="nav__link" href="{url}"{cur}>{wort} {CHEV}</a>'
                f'<div class="nav__menu"><div class="wrap grid">{"".join(spalten)}</div></div></div>')
        else:
            teile.append(f'<div class="nav__item"><a class="nav__link" href="{url}"{cur}>{wort}</a></div>')
    return f'''<header class="nav">
  <div class="wrap nav__bar">
    <a class="skip-link" href="#inhalt">Zum Inhalt</a>
    {logo_html("nv-g-kopf")}
    <nav class="nav__links" aria-label="Hauptmenü">
      {"".join(teile)}
      <a class="btn btn--primary nav__sheet-cta" href="#anfrage">{HAUPTAKTION}</a>
    </nav>
    <div class="nav__actions">
      {A11Y_KNOPF}
      <a class="btn btn--primary" href="#anfrage">{HAUPTAKTION}</a>
    </div>
    <button class="nav__toggle" type="button" aria-expanded="false" aria-label="Menü"><svg width="18" height="18" viewBox="0 0 18 18" aria-hidden="true"><path d="M2 5h14M2 13h14" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg></button>
  </div>
</header>'''


def anfrage_html(meta):
    seite = meta["slug"] or "start"
    a = meta.get("anfrage_bild") or {"name": "roboter-gruppenfoto", "alt": "Gäste in Abendkleidern stellen sich mit dem Roboter zum Gruppenfoto auf", "pos": "50% 40%"}
    bild = bild_tag({"name": a["name"], "alt": a["alt"], "subject": a.get("subject", a["alt"]),
                     "extra": f'style="--pos: {a.get("pos", "50% 50%")}"'}, lazy=True, sizes="(min-width: 1024px) 640px, 100vw")
    return f'''<section class="section" id="anfrage" style="--hm: 2" aria-labelledby="anfrage-h">
    <div class="wrap grid grid--top">
      <div class="span-5 stack-5">
        <div class="section-head">
          <h2 id="anfrage-h">Angebot für Ihren Veranstaltungstag</h2>
          <p>Schreiben Sie uns Datum und Ort. Das Angebot mit Gesamtpreis erhalten Sie {CFG["antwort"]}. Eine Anzahlung verlangen wir nicht.</p>
        </div>
        <form class="form" action="{CFG["form_endpoint"]}" method="post" data-endpoint="{CFG["form_endpoint"]}" data-sent="Vielen Dank, Ihre Anfrage ist bei uns eingegangen. Wir antworten {CFG["antwort"]}." data-fix="Bitte prüfen Sie die markierten Felder ({{n}})." data-sending="Wird gesendet …" data-failed="Nicht gesendet: Die Verbindung ist fehlgeschlagen. Ihre Eingaben bleiben erhalten. Bitte versuchen Sie es erneut oder schreiben Sie an {CFG["email"]}." novalidate>
          <input type="hidden" name="_subject" value="Terminanfrage novarobots.de">
          <input type="hidden" name="seite" value="{seite}">
          <div class="field"><label for="f-name">Name</label>
            <input id="f-name" name="name" type="text" autocomplete="name" required aria-describedby="f-name-err">
            <p class="field__error" id="f-name-err" hidden>Bitte geben Sie Ihren Namen ein.</p></div>
          <div class="field"><label for="f-email">E-Mail</label>
            <input id="f-email" name="email" type="email" autocomplete="email" inputmode="email" required aria-describedby="f-email-err">
            <p class="field__error" id="f-email-err" hidden>Bitte geben Sie eine gültige E-Mail-Adresse ein, z. B. name@firma.de.</p></div>
          <div class="field"><label for="f-datum">Datum</label>
            <input id="f-datum" name="datum" type="text" autocomplete="off" required aria-describedby="f-datum-err">
            <p class="field__error" id="f-datum-err" hidden>Bitte geben Sie das Datum ein, gern auch ungefähr, z. B. „Mitte März“.</p></div>
          <div class="field"><label for="f-ort">Stadt</label>
            <input id="f-ort" name="ort" type="text" autocomplete="address-level2" required aria-describedby="f-ort-err">
            <p class="field__error" id="f-ort-err" hidden>Bitte geben Sie die Stadt ein, in der die Veranstaltung stattfindet.</p></div>
          <div class="field field--full"><label for="f-nachricht">Anlass, Wünsche, Telefon für Rückfragen (freiwillig)</label>
            <textarea id="f-nachricht" name="nachricht" rows="3"></textarea></div>
          <div class="btn-row"><button class="btn btn--primary" type="submit">{HAUPTAKTION}</button></div>
          <p class="form__status" role="status" data-form-status></p>
          <p class="t-small">Lieber per E-Mail: <a class="link mail" href="mailto:{CFG["email"]}">{CFG["email"]}</a>. Wir nutzen Ihre Angaben nur für die Anfrage (<a class="link" href="/datenschutz/">Datenschutz</a>).</p>
        </form>
      </div>
      <figure class="side-photo span-6 start-7">{bild}</figure>
    </div>
  </section>'''




def schluss_html(meta):
    s = meta["schluss"]
    bild = bild_tag({"name": s["bild"], "alt": s["alt"], "subject": s.get("subject", s["alt"]),
                     "extra": f'style="--pos: {s.get("pos", "50% 50%")}"'}, lazy=True, sizes="(min-width: 1400px) 1320px, 100vw")
    spalten = "".join(
        f'<div class="nv-foot__col"><h3>{t}</h3><ul>' +
        "".join(f'<li><a href="{u}">{html.escape(n)}</a></li>' for n, u in links) + "</ul></div>"
        for t, links in FUSS_SPALTEN)
    return f'''<footer class="nv-close" id="contact" aria-labelledby="close-h">
  <div class="wrap">
    <div class="nv-close__cta">
      <div><h2 id="close-h">{s["h2"]}</h2><p>{s["zeile"]}</p></div>
      <a class="btn btn--primary" href="{s.get("ziel", "#anfrage")}">{s.get("aktion", HAUPTAKTION)}<svg class="nv-arrow" viewBox="0 0 16 16" aria-hidden="true"><path d="M2 8h11M9 4l4 4-4 4"/></svg></a>
    </div>
    <div class="nv-close__media">{bild}</div>
  </div>
  <div class="nv-foot">
    <div class="wrap">
      <div class="nv-foot__grid">
        <div>
          {logo_html("nv-g-fuss")}
          <p class="nv-foot__lede">Humanoide Roboter mit Operator für Veranstaltungen in Deutschland.</p>
          <a class="nv-foot__mail" href="mailto:{CFG["email"]}">{CFG["email"]}</a>
        </div>
        {spalten}
      </div>
      <div class="nv-foot__legal">
        <span>&copy; {date.today().year} {BRAND} &nbsp; <a href="/impressum/">Impressum</a> &nbsp; <a href="/datenschutz/">Datenschutz</a></span>
        <span>Unitree und G1 sind Marken von Unitree Robotics.</span>
      </div>
    </div>
  </div>
</footer>
'''


# ------------------------------------------------------------------ Bilder und Videos

_BILDMASSE = {}
BENUTZT = {"img": set(), "video": set()}   # nur verwendete Medien kommen auf den Server


def bildmasse(datei):
    if datei not in _BILDMASSE:
        out = subprocess.run(["identify", "-format", "%w %h", str(datei)], capture_output=True, text=True).stdout.split()
        _BILDMASSE[datei] = (int(out[0]), int(out[1]))
    return _BILDMASSE[datei]


def bild_tag(a, lazy=True, sizes="(min-width: 1024px) 640px, (max-width: 639px) 600px, 100vw", klasse=""):
    name = a["name"]
    gross = MEDIEN / "img" / f"{name}.webp"
    klein = MEDIEN / "img" / f"{name}-480.webp"
    if not gross.exists():
        warn(f"Bild fehlt: {name}")
        return ""
    BENUTZT["img"].add(name)
    w, h = bildmasse(gross)
    srcset = f"/assets/img/{name}.webp {w}w"
    mittel = MEDIEN / "img" / f"{name}-960.webp"
    if mittel.exists():
        mw, _ = bildmasse(mittel)
        srcset = f"/assets/img/{name}-960.webp {mw}w, " + srcset
    if klein.exists():
        kw, _ = bildmasse(klein)
        srcset = f"/assets/img/{name}-480.webp {kw}w, " + srcset
    attrs = [f'src="/assets/img/{name}.webp"', f'srcset="{srcset}"', f'sizes="{sizes}"',
             f'width="{w}"', f'height="{h}"', f'alt="{html.escape(a["alt"], quote=True)}"',
             'data-source="client"', f'data-subject="{html.escape(a.get("subject") or a["alt"], quote=True)}"']
    if klasse:
        attrs.insert(0, f'class="{klasse}"')
    if lazy:
        attrs.append('loading="lazy" decoding="async"')
    if a.get("extra"):
        attrs.append(a["extra"])
    return "<img " + " ".join(attrs) + ">"


ATTR_RE = re.compile(r'([\w:-]+)(?:="([^"]*)")?')


def ersetze_bilder(text, verwendet):
    def f(m):
        roh = m.group(1)
        attrs = {k: (v if v is not None else "") for k, v in ATTR_RE.findall(roh)}
        name = attrs.pop("data-img")
        if name in verwendet:
            warn(f"Bild doppelt auf einer Seite: {name}")
        verwendet.add(name)
        alt = attrs.pop("alt", None)
        if not alt:
            warn(f"Bild ohne alt: {name}")
            alt = ""
        subject = attrs.pop("data-subject", alt)
        klasse = attrs.pop("class", "")
        sizes = attrs.pop("sizes", "(min-width: 1024px) 640px, (max-width: 639px) 600px, 100vw")
        lazy = "fetchpriority" not in attrs and attrs.pop("loading", "lazy") != "eager"
        extra = " ".join(f'{k}="{v}"' if v != "" else k for k, v in attrs.items())
        return bild_tag({"name": name, "alt": alt, "subject": subject, "extra": extra}, lazy=lazy, sizes=sizes, klasse=klasse)
    return re.sub(r"<img\s+([^>]*data-img=\"[^\"]+\"[^>]*)>", f, text)


def ersetze_videos(text):
    def f(m):
        roh = m.group(1)
        attrs = {k: (v if v is not None else "") for k, v in ATTR_RE.findall(roh)}
        name = attrs.pop("data-video")
        mp4 = MEDIEN / "video" / f"{name}.mp4"
        poster = MEDIEN / "video" / f"{name}.webp"
        if not mp4.exists() or not poster.exists():
            warn(f"Video fehlt: {name}")
            return ""
        BENUTZT["video"].add(name)
        w, h = bildmasse(poster)
        stumm = "muted" in attrs
        for k in ("muted", "loop", "playsinline", "controls", "preload"):
            attrs.pop(k, None)
        extra = " ".join(f'{k}="{v}"' if v != "" else k for k, v in attrs.items())
        steuer = "muted loop playsinline" if stumm else "controls playsinline"
        return (f'<video src="/assets/video/{name}.mp4" poster="/assets/video/{name}.webp" width="{w}" height="{h}" '
                f'{steuer} preload="none" {extra}></video>')
    return re.sub(r"<video\s+([^>]*data-video=\"[^\"]+\"[^>]*)></video>", f, text)


# ------------------------------------------------------------------ FAQ

def faq_html(meta):
    faq = meta.get("faq") or []
    if not faq:
        return ""
    items = "".join(f'<div class="faq__item"><h3>{html.escape(q)}</h3><p>{a}</p></div>' for q, a in faq)
    titel = meta.get("faq_titel", "Häufige Fragen")
    zeile = meta.get("faq_zeile", "")
    fb = meta.get("faq_bild")
    foto = ""
    if fb:
        foto = '<figure class="side-photo phone-only">' + bild_tag({"name": fb["name"], "alt": fb["alt"], "subject": fb.get("subject", fb["alt"]),
                                                       "extra": f'style="--pos: {fb.get("pos", "50% 50%")}"'}, lazy=True,
                                                      sizes="600px") + "</figure>"
    if len(faq) >= 6:
        if not foto:
            warn(f"{meta['slug']}: faq_bild fehlt (Foto am Ende der Fragen auf dem Telefon)")
        # viele Fragen: Kopf über zwei Spalten (ein Bildschirm am Desktop, zwei am Telefon)
        return f'''<section class="section" id="faq" style="--hm: 2" aria-labelledby="fragen-h">
    <div class="wrap">
      <div class="section-head"><h2 id="fragen-h">{titel}</h2><p>{zeile}</p></div>
      <div class="faq faq--grid">{items}</div>
      {foto}
    </div>
  </section>'''
    hm = ' style="--hm: 2"' if fb else ""
    return f'''<section class="section" id="faq"{hm} aria-labelledby="fragen-h">
    <div class="wrap grid grid--top">
      <div class="span-5 stack-5">
        <div class="section-head"><h2 id="fragen-h">{titel}</h2><p>{zeile}</p></div>
      </div>
      <div class="faq span-6 start-7">{items}</div>
      {foto}
    </div>
  </section>'''


EINHEIT_RE = re.compile(r"(\d) (€|%|kg\b|m\b|cm\b|Stunden\b|Minuten\b|Tage\b|Tagen\b|V\b)")


def schutz(text):
    """Zahl und Einheit nie über zwei Zeilen: geschütztes Leerzeichen zwischen ihnen (nur im Text, nicht in Tags)."""
    teile = re.split(r"(<[^>]+>)", text)
    for i, t in enumerate(teile):
        if not t.startswith("<"):
            t = EINHEIT_RE.sub("\\1\u00a0\\2", t)
            t = re.sub(r"(\d) × (\d)", "\\1\u00a0×\u00a0\\2", t)
            teile[i] = t
    return "".join(teile)


def reiner_text(s):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", html.unescape(s))).replace("\u00ad", "").strip()


# ------------------------------------------------------------------ JSON-LD

def jsonld(meta, url, lastmod):
    org = {"@type": "Organization", "@id": f"{DOMAIN}/#organisation", "name": BRAND, "url": f"{DOMAIN}/",
           "email": CFG["email"], "logo": f"{DOMAIN}/assets/logo.png",
           "areaServed": {"@type": "Country", "name": "Deutschland"}}
    graph = [org,
             {"@type": "WebSite", "@id": f"{DOMAIN}/#website", "url": f"{DOMAIN}/", "name": BRAND,
              "inLanguage": "de-DE", "publisher": {"@id": f"{DOMAIN}/#organisation"}}]
    seite = {"@type": "WebPage", "@id": f"{url}#webseite", "url": url, "name": meta["title"],
             "description": meta["description"], "inLanguage": "de-DE",
             "isPartOf": {"@id": f"{DOMAIN}/#website"}, "dateModified": lastmod}
    if meta.get("share"):
        seite["primaryImageOfPage"] = f"{DOMAIN}/assets/img/{meta['share']}.webp"
    crumbs = meta.get("crumbs") or []
    if crumbs:
        liste = [{"@type": "ListItem", "position": 1, "name": "Startseite", "item": f"{DOMAIN}/"}]
        for i, (n, u) in enumerate(crumbs, start=2):
            liste.append({"@type": "ListItem", "position": i, "name": n, "item": DOMAIN + u})
        graph.append({"@type": "BreadcrumbList", "@id": f"{url}#brotkrumen", "itemListElement": liste})
        seite["breadcrumb"] = {"@id": f"{url}#brotkrumen"}
    graph.append(seite)
    if meta.get("service"):
        sv = meta["service"]
        # Städteseiten zeigen Preise mit Anfahrt: dieselben Beträge stehen dann auch im Angebot (sichtbar = strukturiert)
        km = KM[sv["stadt"]] if sv.get("stadt") else None
        graph.append({
            "@type": "Service", "@id": f"{url}#leistung", "name": sv["name"], "serviceType": sv.get("typ", sv["name"]),
            "description": sv.get("beschreibung", meta["description"]),
            "provider": {"@id": f"{DOMAIN}/#organisation"}, "areaServed": {"@type": "Country", "name": "Deutschland"},
            "offers": {"@type": "AggregateOffer", "priceCurrency": "EUR", "url": url,
                       "lowPrice": str(preis(2, 1, km)["summe"]), "highPrice": str(preis(8, 1, km)["summe"]),
                       "description": (f"Netto inklusive Anfahrt nach {sv['stadt']}: " if km else "Netto ohne Anfahrt: ")
                                      + "Auftritt von 2 Stunden bis zu einem ganzen Veranstaltungstag"}})
    if meta.get("artikel"):
        ar = meta["artikel"]
        graph.append({"@type": "Article", "@id": f"{url}#artikel", "headline": reiner_text(meta["h1"]),
                      "description": meta["description"], "inLanguage": "de-DE",
                      "datePublished": ar["veroeffentlicht"], "dateModified": lastmod,
                      "author": {"@id": f"{DOMAIN}/#organisation"}, "publisher": {"@id": f"{DOMAIN}/#organisation"},
                      "mainEntityOfPage": {"@id": f"{url}#webseite"},
                      "image": f"{DOMAIN}/assets/img/{meta['share']}.webp"})
    if meta.get("faq"):
        graph.append({"@type": "FAQPage", "@id": f"{url}#fragen", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": reiner_text(a)}}
            for q, a in meta["faq"]]})
    return json.dumps({"@context": "https://schema.org", "@graph": graph}, ensure_ascii=False, indent=1)


# ------------------------------------------------------------------ Seite

MOMENTE_KOPF = '<script>document.documentElement.classList.add(\'mo-js\');setTimeout(()=>document.documentElement.classList.add(\'mo-safe\'),2500)</script>'


def kopf(meta, url, lastmod):
    index = meta.get("index", True)
    robots = "index, follow, max-image-preview:large" if index else "noindex, follow"
    share = f"{DOMAIN}/assets/share/{meta['slug'] or 'start'}.jpg"
    momente = meta.get("momente", [])
    mo = ""
    if momente:
        mo = MOMENTE_KOPF + '\n<link rel="modulepreload" href="/assets/moments/moments.js"><link rel="modulepreload" href="/assets/moments/lib.js">' + \
             "".join(f'<link rel="modulepreload" href="/assets/moments/{m}/moment.js">' for m in momente)
    t = html.escape(meta["title"], quote=True)
    d = html.escape(meta["description"], quote=True)
    return f'''<!doctype html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{t}</title>
<meta name="description" content="{d}">
<meta name="robots" content="{robots}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="{'article' if meta.get('artikel') else 'website'}">
<meta property="og:locale" content="de_DE">
<meta property="og:site_name" content="{BRAND}">
<meta property="og:title" content="{html.escape(meta.get('og_title', meta['title']), quote=True)}">
<meta property="og:description" content="{d}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{share}">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="icon" href="/favicon.ico" sizes="32x32">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta name="theme-color" content="#f2f1ec">
<meta name="site-kind" content="other">
<meta name="page-type" content="service">
<link rel="preload" href="/assets/fonts/big-shoulders-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/assets/fonts/hanken-grotesk-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/assets/nova.css">
<script>(function(){{var h=document.documentElement;h.classList.add('nv-js');window.__nvSafe=setTimeout(function(){{h.classList.add('nv-safe')}},3500);try{{var s=JSON.parse(localStorage.getItem('nv-a11y')||'{{}}'),g={{'2':1.15,'3':1.3,'4':1.5}};if(g[s.groesse])h.style.setProperty('--nv-fs',g[s.groesse]);if(s.kontrast)h.dataset.nvKontrast=s.kontrast;if(s.motion)h.dataset.nvMotion=s.motion;if(s.links)h.dataset.nvLinks=s.links;if(s.schrift)h.dataset.nvSchrift=s.schrift;if(s.abstand)h.dataset.nvAbstand=s.abstand}}catch(e){{}}}})()</script>
{mo}
<script type="application/ld+json">
{jsonld(meta, url, lastmod)}
</script>
</head>'''


def brotkrumen(meta):
    crumbs = meta.get("crumbs") or []
    if not crumbs:
        return ""
    teile = ['<a href="/">Startseite</a>']
    for i, (n, u) in enumerate(crumbs):
        if i == len(crumbs) - 1:
            teile.append(f'<span aria-current="page">{html.escape(n)}</span>')
        else:
            teile.append(f'<a href="{u}">{html.escape(n)}</a>')
    return '<nav class="crumbs hero__kicker" aria-label="Brotkrümelnavigation">' + '<span aria-hidden="true">/</span>'.join(teile) + "</nav>"


def _ersetze(t):
    for k, v in ERSATZ.items():
        t = t.replace(k, v)
    return t


def lies_seite(pfad):
    roh = pfad.read_text(encoding="utf-8")
    m = re.match(r"\s*<!--meta\s*(\{.*?\})\s*-->\s*(.*)", roh, re.S)
    if not m:
        sys.exit(f"{pfad.name}: kein <!--meta {{...}}--> am Anfang")
    meta = json.loads(m.group(1))
    return meta, m.group(2)


def versionieren():
    """Hängt an CSS und JS einen Inhalts-Fingerabdruck (?v=…): Browser laden nach jeder Änderung die neue Datei,
    obwohl der Server diese Dateien eine Woche zwischenspeichern lässt."""
    marken = {}
    for name in ("nova.css", "nova.js", "system.js", "rechner.js"):
        f = OUT / "assets" / name
        if f.exists():
            marken[name] = hashlib.sha256(f.read_bytes()).hexdigest()[:10]
    for seite in OUT.rglob("*.html"):
        t = seite.read_text(encoding="utf-8")
        n = re.sub(r'(["\'])/assets/(nova\.css|nova\.js|system\.js|rechner\.js)\1',
                   lambda m: f'{m.group(1)}/assets/{m.group(2)}?v={marken.get(m.group(2), "1")}{m.group(1)}', t)
        if n != t:
            seite.write_text(n, encoding="utf-8")


def baue():
    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    # Kit-Dateien unverändert, eigene Dateien daneben
    for rel in KIT_DATEIEN:
        ziel = OUT / "assets" / rel
        ziel.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(KIT / rel, ziel)
    (OUT / "assets" / "img").mkdir(parents=True)
    (OUT / "assets" / "video").mkdir(parents=True)
    if (MEDIEN / "share").exists():
        shutil.copytree(MEDIEN / "share", OUT / "assets" / "share")
    shutil.copytree(ROOT / "fonts", OUT / "assets" / "fonts")
    shutil.copy2(MEDIEN / "logo.png", OUT / "assets" / "logo.png")
    css_klein(ROOT / "nova.css", OUT / "assets" / "nova.css")
    shutil.copytree(MEDIEN / "nova", OUT / "assets" / "nova")
    # das 3D-Modell und sein Programm bekommen einen Fingerabdruck, damit Browser nach einer Änderung neu laden
    geist_v = hashlib.sha256((MEDIEN / "nova" / "geist.js").read_bytes() + (MEDIEN / "nova" / "g1.glb").read_bytes()).hexdigest()[:10]
    (OUT / "assets" / "nova.js").write_text((ROOT / "nova.js").read_text(encoding="utf-8").replace("__GEIST_V__", geist_v), encoding="utf-8")
    shutil.copy2(ROOT / "rechner.js", OUT / "assets" / "rechner.js")
    for f in STATISCH.iterdir():
        if f.is_file():
            shutil.copy2(f, OUT / f.name)

    stand = json.loads(LASTMOD.read_text(encoding="utf-8")) if LASTMOD.exists() else {}
    seiten = []
    titel_set, desc_set, h1_set = {}, {}, {}
    for pfad in sorted(SEITEN.glob("*.html")):
        meta, inhalt = lies_seite(pfad)
        slug = meta["slug"]
        url = f"{DOMAIN}/{slug + '/' if slug else ''}" if slug != "404" else f"{DOMAIN}/404.html"
        for k, v in ERSATZ.items():
            inhalt = inhalt.replace(k, v)
        inhalt = beispiele(inhalt)
        inhalt = inhalt.replace("<!--rechner-->", rechner_html())
        if meta.get("faq"):
            meta["faq"] = [[beispiele(_ersetze(q)), beispiele(_ersetze(a))] for q, a in meta["faq"]]
        for _k in ("description", "title"):
            meta[_k] = beispiele(_ersetze(meta[_k]))
        if meta.get("schluss"):
            meta["schluss"]["zeile"] = beispiele(_ersetze(meta["schluss"]["zeile"]))
        if meta.get("service", {}).get("beschreibung"):
            meta["service"]["beschreibung"] = _ersetze(meta["service"]["beschreibung"])
        verwendet = set()
        inhalt = ersetze_bilder(inhalt, verwendet)
        inhalt = ersetze_videos(inhalt)
        inhalt = schutz(inhalt)
        # Preise in Zeilenlisten groß setzen, Textwerte normal (Erscheinungsbild v3)
        inhalt = re.sub(r'<span class="rows__value">((?:ab |bis )?[\d.,\u00a0 ]+\u00a0?€[^<]*)</span>',
                        r'<span class="rows__value rows__value--preis">\1</span>', inhalt)
        if meta.get("faq"):
            meta["faq"] = [[q, schutz(a)] for q, a in meta["faq"]]
        inhalt = inhalt.replace("<!--faq-->", faq_html(meta))
        inhalt = inhalt.replace("<!--anfrage-->", anfrage_html(meta))
        inhalt = inhalt.replace("<!--brotkrumen-->", brotkrumen(meta))
        for k, v in ERSATZ.items():
            inhalt = inhalt.replace(k, v)
        if meta.get("schluss", {}).get("bild") in verwendet:
            warn(f"{slug}: Schlussbild schon oben verwendet")
        # lastmod nur bei echter Änderung
        fingerprint = hashlib.sha256((json.dumps(meta, sort_keys=True) + inhalt).encode()).hexdigest()
        alt = stand.get(slug or "/")
        if not alt or alt["hash"] != fingerprint:
            stand[slug or "/"] = {"hash": fingerprint, "lastmod": HEUTE}
        lastmod = stand[slug or "/"]["lastmod"]

        kommentar = ("<!-- type: service · deal: hero split, nav nav-centre, close close-photo, footer footer-dark, "
                     "look nova-editorial v3 2026-12 (nova.css, nova.js), type big shoulders + hanken grotesk · "
                     f"moments: {', '.join(meta.get('momente', [])) or 'none'} -->")
        _h1 = re.search(r"<h1[^>]*>(.*?)</h1>", inhalt, re.S)
        meta["h1"] = _h1.group(1) if _h1 else ""
        koerper = schutz(nav_html(meta.get("nav")) + f'\n<main id="inhalt">\n{inhalt.strip()}\n</main>\n' + schluss_html(meta))
        if 'id="anfrage"' not in koerper:
            # Seiten ohne Formular (Impressum, Datenschutz, 404): die Hauptaktion führt zum Formular auf /kontakt/
            koerper = koerper.replace('href="#anfrage"', 'href="/kontakt/#anfrage"')
        seite_html = (kopf(meta, url, lastmod) + "\n<body>\n" + kommentar + "\n" + koerper +
                      ('\n<script src="/assets/rechner.js" defer></script>' if 'id="rechner"' in koerper else '') +
                      '\n<script type="module" src="/assets/system.js"></script>\n'
                      '<script type="module" src="/assets/nova.js"></script>\n</body>\n</html>\n')
        if slug == "404":
            ziel = OUT / "404.html"
        else:
            ziel = OUT / slug / "index.html" if slug else OUT / "index.html"
        ziel.parent.mkdir(parents=True, exist_ok=True)
        ziel.write_text(seite_html, encoding="utf-8")

        # Prüfungen
        for rest in re.findall(r"\{\{[^}]+\}\}|<!--(?:faq|anfrage|brotkrumen)-->", seite_html):
            warn(f"{slug}: Platzhalter übrig: {rest}")
        h1s = re.findall(r"<h1[^>]*>(.*?)</h1>", seite_html, re.S)
        if len(h1s) != 1:
            warn(f"{slug}: {len(h1s)} h1")
        meta["h1"] = h1s[0] if h1s else ""
        if meta.get("index", True):
            if not 30 <= len(meta["title"]) <= 62:
                warn(f"{slug}: Titel {len(meta['title'])} Zeichen")
            if not 110 <= len(meta["description"]) <= 160:
                warn(f"{slug}: Beschreibung {len(meta['description'])} Zeichen")
            for menge, wert, art in ((titel_set, meta["title"], "Titel"), (desc_set, meta["description"], "Beschreibung"),
                                    (h1_set, reiner_text(meta["h1"]), "h1")):
                if wert in menge:
                    warn(f"{slug}: {art} doppelt mit {menge[wert]}")
                menge[wert] = slug
        for q, a in meta.get("faq") or []:
            if html.escape(q) not in seite_html:
                warn(f"{slug}: FAQ-Frage nicht sichtbar: {q}")
        seiten.append((meta, url, lastmod))

    # JSON-LD braucht meta["h1"] für Artikel: zweiter Durchlauf nur für Artikel
    for meta, url, lastmod in seiten:
        if meta.get("artikel"):
            ziel = OUT / meta["slug"] / "index.html"
            text = ziel.read_text(encoding="utf-8")
            text = re.sub(r'<script type="application/ld\+json">.*?</script>',
                          lambda _m: f'<script type="application/ld+json">\n{jsonld(meta, url, lastmod)}\n</script>', text, count=1, flags=re.S)
            ziel.write_text(text, encoding="utf-8")

    for name in sorted(BENUTZT["img"]):
        for f in (MEDIEN / "img").glob(f"{name}*.webp"):
            if f.stem in (name, name + "-480", name + "-960"):
                shutil.copy2(f, OUT / "assets" / "img" / f.name)
    for name in sorted(BENUTZT["video"]):
        for endung in (".mp4", ".webp"):
            shutil.copy2(MEDIEN / "video" / f"{name}{endung}", OUT / "assets" / "video" / f"{name}{endung}")
    # Teilen-Bilder: je Seite eine Datei, sonst fällt og:image auf das Bild der Startseite zurück
    LASTMOD.write_text(json.dumps(stand, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")

    # Sitemap: nur indexierbare Seiten
    eintraege = "".join(
        f"<url><loc>{url}</loc><lastmod>{lastmod}</lastmod></url>\n"
        for meta, url, lastmod in sorted(seiten, key=lambda s: (s[0]["slug"] != "", s[0]["slug"]))
        if meta.get("index", True) and meta["slug"] != "404")
    (OUT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + eintraege + "</urlset>\n", encoding="utf-8")

    pruefe_rechner()
    versionieren()
    print(f"{len(seiten)} Seiten gebaut.")
    for w in WARNUNGEN:
        print("WARNUNG:", w)
    return 1 if WARNUNGEN else 0


if __name__ == "__main__":
    sys.exit(baue())
