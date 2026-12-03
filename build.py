#!/usr/bin/env python3
"""Generator der Website robonova.de.

Quellen:  inhalt/*.html   (Kopf als JSON in <!--meta ... -->, danach der Seitentext)
          assets/          (CSS, JS, Schriften, Bilder, Videos)
          config.json      (Domain, Kontakt, Firmendaten, Preise)
Ausgabe:  site/            (fertige statische Website, Verzeichnis-URLs mit /)

Strukturierte Daten werden aus denselben Daten erzeugt, die sichtbar auf der Seite stehen
(FAQ, Preise, Brotkrumen, Videos). lastmod in der Sitemap ändert sich nur, wenn sich der
sichtbare Inhalt einer Seite ändert (Fingerabdruck in werkzeuge/lastmod.json).
"""
import hashlib
import html
import json
import os
import re
import shutil
import subprocess
import sys
from datetime import date

WURZEL = os.path.dirname(os.path.abspath(__file__))
CFG = json.load(open(os.path.join(WURZEL, 'config.json'), encoding='utf-8'))
DOMAIN = CFG['domain'].rstrip('/')
HEUTE = date.today().isoformat()
AUS = os.path.join(WURZEL, 'site')
ESC = html.escape


def preis(n):
    return f'{n:,.0f}'.replace(',', '.') + ' €'


TAG = CFG['preise']['tag']
TAG_RABATT = round(TAG * (1 - CFG['preise']['rabatt_mehrtage']))
HUND = CFG['preise']['roboterhund']

# ——— Medien: nur echte Aufnahmen aus eigenen Einsätzen, Bildunterschriften wie belegt ———
MEDIEN = {
    'roboter-tanzt-neben-dj': ('Humanoider Roboter tanzt auf einer Bühne in rotem Licht neben dem DJ-Pult', 'Abendveranstaltung, Bühne mit DJ'),
    'roboter-buehne-rotes-licht': ('Humanoider Roboter im T-Shirt auf einer Bühne in rotem Licht, im Hintergrund der DJ', 'Abendveranstaltung, Auftritt auf der Bühne'),
    'roboter-auf-der-buehne': ('Humanoider Roboter auf der Bühne mit erhobenem Arm, daneben der DJ', 'Abendveranstaltung, Bühnenblock'),
    'roboter-choreografie-buehne': ('Humanoider Roboter zeigt auf der Bühne eine Choreografie', 'Choreografie auf der Bühne'),
    'roboter-tanzt-mit-gaesten': ('Humanoider Roboter tanzt mit Gästen auf der Tanzfläche', 'Tanzfläche, Abendprogramm'),
    'roboter-tanzflaeche-gala': ('Humanoider Roboter tanzt zwischen Gästen auf einer beleuchteten Tanzfläche', 'Gala, Tanzfläche'),
    'roboter-fotos-mit-gaesten': ('Gäste in Abendgarderobe posieren mit dem humanoiden Roboter für ein Foto', 'Fotos mit Gästen im Foyer'),
    'roboter-gruppenfoto': ('Gruppenfoto von Gästen mit dem humanoiden Roboter in der Mitte', 'Gruppenfoto zum Abschluss'),
    'roboter-tanz-foyer': ('Humanoider Roboter tanzt im Foyer, Gäste schauen zu', 'Tanz im Foyer'),
    'women-in-tech-summit-laufsteg': ('Humanoider Roboter auf dem rosa Laufsteg des Women in Tech Summit', 'Women in Tech Summit, EXPO XXI Warschau'),
    'women-in-tech-summit-publikum': ('Teilnehmerinnen des Women in Tech Summit filmen den humanoiden Roboter mit dem Handy', 'Women in Tech Summit, mitten im Publikum'),
    'messe-mspo-rekord-gruppe': ('Humanoider Roboter in den Farben der Rekord-Gruppe am Messestand auf der MSPO in Kielce', 'Rekord-Gruppe, Messe MSPO in Kielce'),
    'messe-warsaw-medical-expo': ('Humanoider Roboter am Stand von Dream-Med auf der Warsaw Medical Expo', 'Dream-Med, Warsaw Medical Expo'),
    'messe-immobilien-stand': ('Humanoider Roboter im T-Shirt eines Bauträgers am Messestand', 'Matys Development, Immobilienmesse in Stettin'),
    'lex-ai-danzig-altstadt': ('Humanoider Roboter im LEX-AI-T-Shirt in der Danziger Altstadt, Passanten fotografieren ihn', 'LEX AI, Langer Markt in Danzig'),
    'lex-ai-danzig-aktentasche': ('Humanoider Roboter als KI-Anwalt mit Aktentasche in der Altstadt', 'LEX AI, Kampagne in Danzig'),
    'dresdner-schloessernacht-ballsaal': ('Humanoider Roboter im Smoking im Ballsaal eines Palais', 'Dresdner Schlössernacht, Ballsaal'),
    'dresdner-schloessernacht-gaeste': ('Humanoider Roboter unter den Gästen einer Gala', 'Dresdner Schlössernacht, unter den Gästen'),
    'dresdner-schloessernacht-nacht': ('Humanoider Roboter mit rotem Umhang und Krone nachts vor einem Palais', 'Dresdner Schlössernacht, nachts vor dem Palais'),
    'eco-studio-finale-buehne': ('Humanoider Roboter auf der Bühne eines Finales in rotem Licht', 'Finale Eco Studio, Warschau'),
    'eco-studio-finale-moderation': ('Humanoider Roboter auf der Bühne zwischen den Moderatoren', 'Finale Eco Studio, mit der Moderation'),
    'kopernikus-wissenschaftszentrum': ('Humanoider Roboter in der Ausstellung eines Wissenschaftszentrums bei einem Abendprogramm', 'Kopernikus-Wissenschaftszentrum, Warschau'),
    'yeah-gym-branding': ('Humanoider Roboter im T-Shirt eines Fitnessclubs winkt zur Begrüßung', 'YEAH GYM, Breslau: Branding mit Club-T-Shirt'),
    'hochzeit-tanzflaeche': ('Humanoider Roboter im Nebel auf der Tanzfläche einer Hochzeit', 'Hochzeitsfeier, Tanzfläche'),
    'maerchennacht-arkaden': ('Humanoider Roboter in beleuchteten Arkaden bei einer Abendveranstaltung im Park', 'Märchennacht im Park von Przelewice'),
    'unternehmertreffen-terrasse': ('Humanoider Roboter winkt auf einer Terrasse über einem Jachthafen', 'Unternehmertreffen in Nikolaiken'),
}
VIDEOS = {
    'roboter-tanzt-mit-gaesten': ('Humanoider Roboter tanzt mit Gästen', 'Der Unitree G1 tanzt bei einer Abendveranstaltung zwischen den Gästen auf der Tanzfläche.'),
    'roboter-tanzflaeche-abend': ('Roboter auf der Tanzfläche einer Gala', 'Der humanoide Roboter auf einer vollen Tanzfläche während des Abendprogramms einer Gala.'),
    'roboter-fotos-gaeste': ('Fotos mit dem humanoiden Roboter', 'Gäste posieren im Foyer mit dem humanoiden Roboter für Fotos.'),
    'roboter-buehne-dj': ('Roboter auf der Bühne mit DJ', 'Der humanoide Roboter auf einer Bühne in rotem Licht, neben dem DJ.'),
    'roboter-tanzshow': ('Tanzshow des Unitree G1', 'Der Unitree G1 tanzt eine Choreografie zur Musik. Auf der Brust trägt er das Logo unserer Partnermarke 33bots.'),
    'roboter-begruessung': ('Begrüßung durch den Roboter', 'Der Unitree G1 begrüßt mit Geste und Stimme. Auf der Brust trägt er das Logo unserer Partnermarke 33bots.'),
    'roboter-interaktion': ('Winken, High Five, Posen', 'Der Roboter winkt, gibt High Fives und hält Posen für Fotos.'),
    'roboter-laeuft': ('Der Unitree G1 in Bewegung', 'Der humanoide Roboter läuft frei auf zwei Beinen über die Fläche.'),
    'roboter-branding': ('Branding auf der Brust', 'Logo und QR-Code auf der Brust des Roboters, hier mit dem Logo unserer Partnermarke 33bots.'),
}


def masse(pfad):
    try:
        w, h = subprocess.check_output(['identify', '-format', '%w %h', pfad + '[0]'], text=True).split()
        return int(w), int(h)
    except Exception:
        return 900, 1200


# ——— Seitenquellen lesen ———
def lade_seiten():
    seiten = []
    for datei in sorted(os.listdir(os.path.join(WURZEL, 'inhalt'))):
        if not datei.endswith('.html'):
            continue
        roh = open(os.path.join(WURZEL, 'inhalt', datei), encoding='utf-8').read()
        m = re.match(r'\s*<!--meta\s*(\{.*?\})\s*-->\s*(.*)$', roh, re.S)
        if not m:
            sys.exit(f'{datei}: Kopf <!--meta {{...}} --> fehlt')
        meta = json.loads(m.group(1))
        meta['quelle'] = datei
        meta['body'] = m.group(2)
        meta.setdefault('index', True)
        meta.setdefault('anfrage', True)
        meta.setdefault('faq', [])
        seiten.append(meta)
    return seiten


def url(slug):
    return f'{DOMAIN}/' + (f'{slug}/' if slug else '')


def rel(slug):
    return '/' + (f'{slug}/' if slug else '')


# ——— Bausteine ———
def bild(name, klasse='', groessen='(min-width: 960px) 30vw, 90vw', lazy=True, prio=False):
    alt, _ = MEDIEN[name]
    w, h = masse(os.path.join(WURZEL, 'assets/img', name + '.webp'))
    ld = '' if not lazy else ' loading="lazy"'
    fp = ' fetchpriority="high"' if prio else ''
    return (f'<img class="{klasse}" src="/img/{name}.webp" srcset="/img/{name}-480.webp 480w, /img/{name}.webp {w}w" '
            f'sizes="{groessen}" width="{w}" height="{h}" alt="{ESC(alt)}" decoding="async"{ld}{fp}>')


def galerie(namen):
    teile = []
    for n in namen:
        teile.append(f'<figure class="galerie__bild">{bild(n)}<figcaption>{ESC(MEDIEN[n][1])}</figcaption></figure>')
    return f'<div class="galerie" data-anim>{"".join(teile)}</div>'


VIDEOS_AUF_SEITE = []


def video(name, klasse='video', auto=True, beschriftung=True):
    titel, text = VIDEOS[name]
    VIDEOS_AUF_SEITE.append(name)
    w, h = masse(os.path.join(WURZEL, 'assets/video', name + '.webp'))
    attr = 'muted loop playsinline preload="none" data-auto' if auto else 'controls playsinline preload="none"'
    cap = f'<figcaption><strong>{ESC(titel)}.</strong> {ESC(text)}</figcaption>' if beschriftung else ''
    return (f'<figure class="{klasse}"><video {attr} poster="/video/{name}.webp" width="{w}" height="{h}" '
            f'aria-label="{ESC(titel)}"><source src="/video/{name}.mp4" type="video/mp4"></video>{cap}</figure>')


def videos(namen):
    return f'<div class="videos" data-anim>{"".join(video(n) for n in namen)}</div>'


def faq_html(faq):
    if not faq:
        return ''
    punkte = ''.join(f'<details class="faq__punkt"><summary><h3>{ESC(q)}</h3><span class="faq__zeichen" aria-hidden="true"></span></summary>'
                     f'<div class="faq__antwort"><p>{a}</p></div></details>' for q, a in faq)
    return (f'<section class="abschnitt faq" id="fragen" aria-labelledby="fragen-h"><div class="rahmen rahmen--schmal">'
            f'<p class="marke">Häufige Fragen</p><h2 id="fragen-h">Was Veranstalter uns am häufigsten fragen</h2>'
            f'<div class="faq__liste">{punkte}</div></div></section>')


def preisbox(kurz=False):
    zwei = TAG_RABATT * 2
    zusatz = '' if kurz else (f'<li><span>Roboterhund als Ergänzung</span><strong>{preis(HUND)}</strong><em>pro Tag, mit eigenem Operator</em></li>')
    return (f'<div class="preisbox" data-anim><div class="preisbox__kopf"><p class="marke">Preis</p>'
            f'<p class="preisbox__betrag"><span>ab</span> {preis(TAG)}</p><p class="preisbox__einheit">pro Veranstaltungstag, netto zzgl. MwSt.</p></div>'
            f'<ul class="preisbox__liste">'
            f'<li><span>Kurzauftritt, einige Stunden</span><strong>unter dem Tagespreis</strong><em>Preis im Angebot</em></li>'
            f'<li><span>Ab zwei Veranstaltungstagen</span><strong>{preis(TAG_RABATT)}</strong><em>je Tag (−15 %), zwei Tage ab {preis(zwei)}</em></li>'
            f'{zusatz}</ul>'
            f'<p class="preisbox__fuss">Inklusive Operator, Anfahrt, Branding und Haftpflichtversicherung. Keine Anzahlung, Rechnung nach der Veranstaltung. '
            f'<a href="/preise/">Alle Preise und Rechenbeispiele</a></p></div>')


ANLAESSE = [
    ('messeroboter-mieten', 'Messe', 'Hält Besucher am Stand an und bringt sie ins Gespräch mit Ihrem Vertrieb.', 'messe-mspo-rekord-gruppe'),
    ('roboter-firmenfeier', 'Firmenfeier', 'Empfang, Fotos mit dem Team und ein Auftritt auf der Tanzfläche.', 'roboter-tanzt-mit-gaesten'),
    ('roboter-weihnachtsfeier', 'Weihnachtsfeier', 'Der Programmpunkt, über den das Team im Januar noch spricht.', 'roboter-gruppenfoto'),
    ('roboter-gala', 'Gala und Preisverleihung', 'Eröffnet mit der Moderation und verkündet die Gewinner auf der Bühne.', 'dresdner-schloessernacht-ballsaal'),
    ('roboter-konferenz', 'Konferenz und Kongress', 'Begrüßt am Check-in, eröffnet den Tag und füllt die Pausen.', 'women-in-tech-summit-laufsteg'),
    ('roboter-hochzeit', 'Hochzeit', 'Empfängt die Gäste, posiert mit dem Brautpaar und tanzt mit.', 'hochzeit-tanzflaeche'),
    ('roboter-eroeffnung', 'Eröffnung und Promotion', 'Holt Passanten in den Laden und trägt Ihr Logo durch die Innenstadt.', 'lex-ai-danzig-altstadt'),
    ('roboter-fuer-eventagenturen', 'Für Eventagenturen', 'Technik, Sicherheit und Abstimmung mit der Location nehmen wir Ihnen ab.', 'eco-studio-finale-buehne'),
]


def anlaesse(ohne=''):
    karten = []
    for slug, titel, text, b in ANLAESSE:
        if slug == ohne:
            continue
        karten.append(f'<a class="anlass" href="/{slug}/"><span class="anlass__bild">{bild(b, groessen="(min-width: 960px) 22vw, 45vw")}</span>'
                      f'<span class="anlass__text"><strong>{titel}</strong><span>{text}</span></span><span class="anlass__pfeil" aria-hidden="true">→</span></a>')
    return f'<div class="anlaesse" data-anim>{"".join(karten)}</div>'


def ablauf():
    schritte = [
        ('Anfrage', 'Sie nennen Datum, Ort und Anlass. Meist antworten wir innerhalb von 30 Minuten.'),
        ('Angebot', 'Sie bekommen einen konkreten Betrag für Ihren Termin, keine Preisspanne und keine Aufschläge danach.'),
        ('Drehbuch und Vertrag', 'Wir legen fest, wann der Roboter wo auftritt, was er sagt und welches Branding er trägt. Eine Anzahlung gibt es nicht.'),
        ('Veranstaltung', 'Der Operator baut auf, testet die Laufwege und bleibt bis zum letzten Auftritt. Sie kümmern sich um Ihre Gäste.'),
        ('Rechnung', 'Die Rechnung kommt nach der Veranstaltung, auf Wunsch mit längerem Zahlungsziel.'),
    ]
    li = ''.join(f'<li><span class="ablauf__nr">{i:02d}</span><strong>{t}</strong><p>{x}</p></li>' for i, (t, x) in enumerate(schritte, 1))
    return f'<ol class="ablauf" data-anim>{li}</ol>'


REFERENZEN = [
    ('Dresdner Schlössernacht', 'Dresden', 'Empfang auf dem roten Teppich und ein Abend im Ballsaal eines Palais.', 'dresdner-schloessernacht-ballsaal'),
    ('Women in Tech Summit', 'EXPO XXI, Warschau', 'Auf dem Laufsteg und mitten im Publikum, laut Veranstalter rund 14.000 Teilnehmende.', 'women-in-tech-summit-publikum'),
    ('Rekord-Gruppe auf der MSPO', 'Messe Kielce', 'Zwei Messetage am Stand einer Unternehmensgruppe, vor reinem Fachpublikum.', 'messe-mspo-rekord-gruppe'),
    ('LEX AI', 'Langer Markt, Danzig', 'Der Roboter als KI-Anwalt in der Altstadt. Berichtet haben Teleexpress und TVP Danzig.', 'lex-ai-danzig-altstadt'),
]


def referenzen():
    k = ''.join(f'<article class="referenz">{bild(b, groessen="(min-width: 960px) 24vw, 80vw")}<div><h3>{ESC(t)}</h3>'
                f'<p class="referenz__ort">{ESC(o)}</p><p>{ESC(x)}</p></div></article>' for t, o, x, b in REFERENZEN)
    return f'<div class="referenzen" data-anim>{k}</div>'


def weiter(slugs, seiten_nach_slug):
    karten = ''.join(f'<a class="weiter__link" href="{rel(s)}"><span>{ESC(seiten_nach_slug[s]["crumb"])}</span><span aria-hidden="true">→</span></a>' for s in slugs)
    return f'<nav class="weiter" aria-label="Weiterlesen"><p class="marke">Weiterlesen</p><div class="weiter__liste">{karten}</div></nav>'


def anfrage(seite):
    anlass_vorwahl = seite.get('anlass', '')
    optionen = ['Messe', 'Firmenfeier', 'Weihnachtsfeier', 'Gala oder Preisverleihung', 'Konferenz oder Kongress',
                'Hochzeit', 'Eröffnung oder Promotion', 'Sonstiges']
    opt = ''.join(f'<option{" selected" if o == anlass_vorwahl else ""}>{o}</option>' for o in optionen)
    return f'''<section class="abschnitt anfrage" id="anfrage" aria-labelledby="anfrage-h">
<div class="rahmen anfrage__raster">
  <div class="anfrage__text">
    <p class="marke">Anfrage</p>
    <h2 id="anfrage-h">Ist Ihr Termin noch frei?</h2>
    <p>Schreiben Sie uns Datum, Ort und Anlass. Sie bekommen eine Antwort mit konkretem Preis, meist innerhalb von 30 Minuten.</p>
    <ul class="haken">
      <li>Keine Anzahlung, Rechnung nach der Veranstaltung</li>
      <li>Operator, Anfahrt, Branding und Versicherung inklusive</li>
      <li>Einsätze in ganz Deutschland</li>
    </ul>
    <p class="anfrage__mail">Lieber per E-Mail? <a href="mailto:{CFG["email"]}">{CFG["email"]}</a></p>
  </div>
  <form class="formular" action="{CFG["form_endpoint"]}" method="POST" data-formular novalidate>
    <input type="hidden" name="_subject" value="Anfrage robonova.de: {ESC(seite["crumb"])}">
    <input type="hidden" name="seite" value="{url(seite["slug"])}">
    <p class="formular__falle" aria-hidden="true"><label>Bitte leer lassen <input type="text" name="_gotcha" tabindex="-1" autocomplete="off"></label></p>
    <div class="feld"><label for="f-anlass">Anlass</label><select id="f-anlass" name="anlass">{opt}</select></div>
    <div class="feld feld--halb"><label for="f-datum">Datum</label><input id="f-datum" name="datum" type="date"></div>
    <div class="feld feld--halb"><label for="f-ort">Stadt oder Location</label><input id="f-ort" name="ort" type="text" autocomplete="address-level2"></div>
    <div class="feld feld--halb"><label for="f-gaeste">Gäste</label><select id="f-gaeste" name="gaeste"><option>bis 100</option><option>100–500</option><option>500–2.000</option><option>über 2.000</option><option>noch offen</option></select></div>
    <div class="feld feld--halb"><label for="f-firma">Firma</label><input id="f-firma" name="firma" type="text" autocomplete="organization"></div>
    <div class="feld feld--halb"><label for="f-name">Name <span aria-hidden="true">*</span></label><input id="f-name" name="name" type="text" autocomplete="name" required></div>
    <div class="feld feld--halb"><label for="f-mail">E-Mail <span aria-hidden="true">*</span></label><input id="f-mail" name="email" type="email" autocomplete="email" required></div>
    <div class="feld"><label for="f-tel">Telefon (optional)</label><input id="f-tel" name="telefon" type="tel" autocomplete="tel"></div>
    <div class="feld"><label for="f-text">Was ist geplant?</label><textarea id="f-text" name="nachricht" rows="4" maxlength="1500" placeholder="Zum Beispiel: Messestand in Halle 4, drei Tage, Begrüßung der Besucher"></textarea></div>
    <p class="formular__hinweis">Wir nutzen Ihre Angaben nur, um Ihre Anfrage zu beantworten. Mehr dazu in der <a href="/datenschutz/">Datenschutzerklärung</a>.</p>
    <button class="knopf knopf--voll" type="submit">Termin und Preis anfragen</button>
    <p class="formular__status" role="status" aria-live="polite"></p>
  </form>
</div>
</section>'''


# ——— Kopf, Navigation, Fuß ———
NAV_LEISTUNGEN = [(s, t) for s, t, _, _ in ANLAESSE]


def kopf_nav(aktiv):
    def a(slug, text, extra=''):
        cur = ' aria-current="page"' if slug == aktiv else ''
        return f'<a href="{rel(slug)}"{cur}{extra}>{text}</a>'
    leist = ''.join(f'<li>{a(s, t)}</li>' for s, t in NAV_LEISTUNGEN)
    return f'''<header class="kopf" data-kopf>
<div class="kopf__innen">
  <a class="logo" href="/" aria-label="Robonova, zur Startseite"><svg viewBox="0 0 28 28" aria-hidden="true" width="28" height="28"><circle cx="14" cy="14" r="13" fill="none" stroke="currentColor" stroke-width="2"/><rect x="7" y="10" width="14" height="7" rx="3.5" fill="currentColor"/><circle cx="11" cy="13.5" r="1.4" fill="#ff4a1c"/><circle cx="17" cy="13.5" r="1.4" fill="#ff4a1c"/></svg><span>robonova</span></a>
  <button class="kopf__menue" type="button" aria-expanded="false" aria-controls="hauptnav" data-menue><span class="sr">Menü</span><span aria-hidden="true"></span></button>
  <nav class="hauptnav" id="hauptnav" aria-label="Hauptnavigation">
    <ul>
      <li class="hauptnav__gruppe"><button type="button" aria-expanded="false" data-untermenue>Anlässe</button><ul class="hauptnav__unter">{leist}</ul></li>
      <li>{a("preise", "Preise")}</li>
      <li>{a("unitree-g1-mieten", "Der Roboter")}</li>
      <li>{a("referenzen", "Referenzen")}</li>
      <li>{a("ablauf-und-technik", "Ablauf und Technik")}</li>
      <li>{a("ueber-uns", "Über uns")}</li>
    </ul>
    <a class="knopf knopf--klein" href="#anfrage">Termin anfragen</a>
  </nav>
</div>
</header>'''


def fuss():
    f = CFG['firma']
    leist = ''.join(f'<li><a href="/{s}/">{t}</a></li>' for s, t in NAV_LEISTUNGEN)
    return f'''<footer class="fuss">
<div class="rahmen fuss__raster">
  <div class="fuss__marke">
    <a class="logo logo--hell" href="/"><svg viewBox="0 0 28 28" aria-hidden="true" width="28" height="28"><circle cx="14" cy="14" r="13" fill="none" stroke="currentColor" stroke-width="2"/><rect x="7" y="10" width="14" height="7" rx="3.5" fill="currentColor"/><circle cx="11" cy="13.5" r="1.4" fill="#ff4a1c"/><circle cx="17" cy="13.5" r="1.4" fill="#ff4a1c"/></svg><span>robonova</span></a>
    <p>Humanoide Roboter mit Operator für Messen, Firmenfeiern, Galas und Konferenzen in ganz Deutschland.</p>
    <p><a href="mailto:{CFG["email"]}">{CFG["email"]}</a></p>
  </div>
  <div><p class="fuss__titel">Anlässe</p><ul>{leist}</ul></div>
  <div><p class="fuss__titel">Robonova</p><ul>
    <li><a href="/preise/">Preise</a></li><li><a href="/unitree-g1-mieten/">Unitree G1 mieten</a></li>
    <li><a href="/referenzen/">Referenzen und Videos</a></li><li><a href="/ablauf-und-technik/">Ablauf und Technik</a></li>
    <li><a href="/ueber-uns/">Über uns</a></li><li><a href="/kontakt/">Kontakt</a></li></ul></div>
  <div><p class="fuss__titel">Rechtliches</p><ul>
    <li><a href="/impressum/">Impressum</a></li><li><a href="/datenschutz/">Datenschutz</a></li></ul>
    <p class="fuss__klein">Alle Preise netto zuzüglich Umsatzsteuer. Robonova ist eine Marke von {feld(f["name"])}.</p>
    <p class="fuss__klein"><a href="{CFG["pl_partner"]}/" hreflang="pl" lang="pl">Polska: robonova.pl</a></p></div>
</div>
<p class="rahmen fuss__unten">© {date.today().year} Robonova · Unitree und G1 sind Marken von Unitree Robotics. Robonova ist ein unabhängiger Vermieter.</p>
</footer>
<div class="leiste" data-leiste><a class="knopf knopf--voll" href="#anfrage">Termin und Preis anfragen</a></div>'''


def json_ld(seite, alle):
    org_id = f'{DOMAIN}/#organisation'
    graph = [{
        '@type': 'Organization', '@id': org_id, 'name': 'Robonova', 'url': f'{DOMAIN}/',
        'logo': f'{DOMAIN}/logo.png', 'email': CFG['email'],
        'description': 'Vermietung humanoider Roboter mit Operator für Veranstaltungen in Deutschland.',
        'areaServed': {'@type': 'Country', 'name': 'Deutschland'},
    }]
    if seite['slug'] == '':
        graph.append({'@type': 'WebSite', '@id': f'{DOMAIN}/#website', 'url': f'{DOMAIN}/', 'name': 'Robonova',
                      'inLanguage': 'de-DE', 'publisher': {'@id': org_id}})
    seite_ld = {'@type': 'WebPage', '@id': url(seite['slug']) + '#seite', 'url': url(seite['slug']), 'name': seite['title'],
                'description': seite['description'], 'inLanguage': 'de-DE', 'isPartOf': {'@id': f'{DOMAIN}/#website'},
                'dateModified': seite.get('lastmod', HEUTE)}
    if seite['slug']:
        seite_ld['breadcrumb'] = {'@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': 'Startseite', 'item': f'{DOMAIN}/'},
            {'@type': 'ListItem', 'position': 2, 'name': seite['crumb'], 'item': url(seite['slug'])}]}
    graph.append(seite_ld)
    if seite.get('service'):
        graph.append({'@type': 'Service', '@id': url(seite['slug']) + '#leistung', 'name': seite['service'],
                      'serviceType': 'Vermietung humanoider Roboter mit Operator', 'provider': {'@id': org_id},
                      'areaServed': {'@type': 'Country', 'name': 'Deutschland'}, 'url': url(seite['slug']),
                      'offers': {'@type': 'Offer', 'priceCurrency': 'EUR', 'price': str(TAG),
                                 'priceSpecification': {'@type': 'UnitPriceSpecification', 'price': str(TAG), 'priceCurrency': 'EUR',
                                                        'unitText': 'Veranstaltungstag', 'valueAddedTaxIncluded': False},
                                 'availability': 'https://schema.org/InStock', 'url': url(seite['slug'])}})
    if seite['faq']:
        graph.append({'@type': 'FAQPage', '@id': url(seite['slug']) + '#fragen', 'mainEntity': [
            {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': re.sub(r'<[^>]+>', '', a)}} for q, a in seite['faq']]})
    for v in dict.fromkeys(seite.get('_videos', [])):
        titel, text = VIDEOS[v]
        graph.append({'@type': 'VideoObject', 'name': titel, 'description': text, 'thumbnailUrl': f'{DOMAIN}/video/{v}.webp',
                      'contentUrl': f'{DOMAIN}/video/{v}.mp4', 'uploadDate': CFG.get('start_datum', HEUTE), 'publisher': {'@id': org_id}})
    return json.dumps({'@context': 'https://schema.org', '@graph': graph}, ensure_ascii=False, separators=(',', ':'))


def kopf_html(seite, alle):
    can = url(seite['slug'])
    robots = 'index, follow, max-image-preview:large' if seite['index'] else 'noindex, follow'
    hreflang = ''
    if seite.get('pl') is not None and seite['index']:
        hreflang = (f'<link rel="alternate" hreflang="de" href="{can}">'
                    f'<link rel="alternate" hreflang="pl" href="{CFG["pl_partner"]}{seite["pl"]}">'
                    f'<link rel="alternate" hreflang="x-default" href="{can}">')
    og = seite.get('og', 'roboter-tanzt-neben-dj')
    gtm = ''
    return f'''<!doctype html>
<html lang="de">
<head>
<meta charset="utf-8">
<script>document.documentElement.classList.add('js')</script>
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{ESC(seite["title"])}</title>
<meta name="description" content="{ESC(seite["description"])}">
<meta name="robots" content="{robots}">
<link rel="canonical" href="{can}">
{hreflang}
<meta property="og:type" content="website">
<meta property="og:locale" content="de_DE">
<meta property="og:site_name" content="Robonova">
<meta property="og:title" content="{ESC(seite["title"])}">
<meta property="og:description" content="{ESC(seite["description"])}">
<meta property="og:url" content="{can}">
<meta property="og:image" content="{DOMAIN}/img/{og}.webp">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#141416">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="preload" href="/fonts/space-grotesk-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="/fonts/plus-jakarta-sans-latin-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="/css/site.css?v={{CSSV}}">
<script type="application/ld+json">{json_ld(seite, alle)}</script>{gtm}
</head>'''


def held(seite):
    h = seite['hero']
    if 'video' in h:
        medien = video(h['video'], klasse='held__video', beschriftung=False)
        # Poster als LCP-Bild vorladen
        seite['_preload'] = f'/video/{h["video"]}.webp'
    else:
        medien = f'<figure class="held__bild">{bild(h["bild"], groessen="(min-width: 960px) 40vw, 92vw", lazy=False, prio=True)}</figure>'
    fakten = ''.join(f'<li><strong>{w}</strong><span>{t}</span></li>' for w, t in h.get('fakten', []))
    krumen = '' if not seite['slug'] else (f'<nav class="krumen" aria-label="Brotkrumen"><ol><li><a href="/">Startseite</a></li>'
                                           f'<li aria-current="page">{ESC(seite["crumb"])}</li></ol></nav>')
    zweit = h.get('zweit', ['Preise ansehen', '/preise/'])
    return f'''<section class="held{' held--start' if not seite['slug'] else ''}" aria-labelledby="h1">
<div class="rahmen held__raster">
  <div class="held__text">
    {krumen}
    <p class="marke marke--licht">{h["eyebrow"]}</p>
    <h1 id="h1">{seite["h1"]}</h1>
    <p class="held__lead">{h["lead"]}</p>
    <div class="held__knoepfe"><a class="knopf knopf--voll" href="#anfrage">Termin und Preis anfragen</a><a class="knopf knopf--rand" href="{zweit[1]}">{zweit[0]}</a></div>
    <ul class="held__fakten">{fakten}</ul>
  </div>
  <div class="held__medien">{medien}<p class="held__live"><span aria-hidden="true"></span>{ESC(h.get("beschriftung", "Aufnahme aus einem echten Einsatz"))}</p></div>
</div>
</section>'''


def feld(wert):
    wert = ESC(str(wert))
    return f'<span class="platzhalter">{wert}</span>' if wert.startswith('[') else wert


def rendere(seite, alle, nach_slug):
    VIDEOS_AUF_SEITE.clear()
    body = seite['body']
    body = re.sub(r'\{\{firma\.(\w+)\}\}', lambda m: feld(CFG['firma'][m.group(1)]), body)
    body = body.replace('{{email}}', CFG['email'])
    ersatz = {
        r'<!--galerie:([^>]+?)-->': lambda m: galerie([x.strip() for x in m.group(1).split(',')]),
        r'<!--videos:([^>]+?)-->': lambda m: videos([x.strip() for x in m.group(1).split(',')]),
        r'<!--video:([^>]+?)-->': lambda m: video(m.group(1).strip(), klasse='video video--einzel'),
        r'<!--bild:([^>]+?)-->': lambda m: f'<figure class="einzelbild">{bild(m.group(1).strip(), groessen="(min-width: 960px) 34vw, 92vw")}<figcaption>{ESC(MEDIEN[m.group(1).strip()][1])}</figcaption></figure>',
        r'\{\{bild:([^}]+)\}\}': lambda m: bild(m.group(1).strip(), groessen='(min-width: 960px) 22vw, 45vw') + f'<figcaption>{ESC(MEDIEN[m.group(1).strip()][1])}</figcaption>',
        r'<!--weiter:([^>]+?)-->': lambda m: weiter([x.strip() for x in m.group(1).split(',')], nach_slug),
        r'<!--anlaesse(?::([^>]*))?-->': lambda m: anlaesse(m.group(1) or ''),
        r'<!--preisbox-->': lambda m: preisbox(),
        r'<!--preisbox:kurz-->': lambda m: preisbox(kurz=True),
        r'<!--ablauf-->': lambda m: ablauf(),
        r'<!--referenzen-->': lambda m: referenzen(),
    }
    hero = held(seite)
    for muster, f in ersatz.items():
        body = re.sub(muster, f, body)
    if '<!--faq-->' in body:
        body = body.replace('<!--faq-->', faq_html(seite['faq']))
    elif seite['faq']:
        body += faq_html(seite['faq'])
    seite['_videos'] = list(VIDEOS_AUF_SEITE)
    teile = [kopf_html(seite, alle)]
    if seite.get('_preload'):
        teile[0] = teile[0].replace('</title>', f'</title>\n<link rel="preload" as="image" href="{seite["_preload"]}" fetchpriority="high">', 1)
    teile.append('<body>\n<a class="springen" href="#inhalt">Zum Inhalt springen</a>')
    teile.append(kopf_nav(seite['slug']))
    teile.append(f'<main id="inhalt">\n{hero}\n{body}\n{anfrage(seite) if seite["anfrage"] else ""}\n</main>')
    teile.append(fuss())
    teile.append('<script src="/js/site.js?v={JSV}" defer></script>\n</body>\n</html>\n')
    return '\n'.join(teile)


def sichtbarer_text(h):
    h = re.sub(r'<script.*?</script>|<style.*?</style>', '', h, flags=re.S)
    m = re.search(r'<main.*?</main>', h, re.S)
    return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', m.group(0) if m else h))).strip()


def kurz_hash(pfad):
    return hashlib.md5(open(pfad, 'rb').read()).hexdigest()[:8]


def main():
    seiten = lade_seiten()
    nach_slug = {s['slug']: s for s in seiten}
    if os.path.isdir(AUS):
        shutil.rmtree(AUS)
    shutil.copytree(os.path.join(WURZEL, 'assets'), AUS)
    for extra in os.listdir(os.path.join(WURZEL, 'statisch')):
        quelle = os.path.join(WURZEL, 'statisch', extra)
        (shutil.copytree if os.path.isdir(quelle) else shutil.copy)(quelle, os.path.join(AUS, extra))
    cssv, jsv = kurz_hash(os.path.join(AUS, 'css/site.css')), kurz_hash(os.path.join(AUS, 'js/site.js'))
    lm_pfad = os.path.join(WURZEL, 'werkzeuge/lastmod.json')
    lm = json.load(open(lm_pfad)) if os.path.exists(lm_pfad) else {}
    karte = []
    for s in seiten:
        h = rendere(s, seiten, nach_slug).replace('{CSSV}', cssv).replace('{JSV}', jsv)
        fp = hashlib.md5(sichtbarer_text(h).encode()).hexdigest()
        alt = lm.get(s['slug'] or '/')
        if not alt or alt['fp'] != fp:
            lm[s['slug'] or '/'] = {'fp': fp, 'lastmod': HEUTE}
        s['lastmod'] = lm[s['slug'] or '/']['lastmod']
        h = rendere(s, seiten, nach_slug).replace('{CSSV}', cssv).replace('{JSV}', jsv)  # mit richtigem dateModified
        ziel = os.path.join(AUS, s['slug'], 'index.html') if s['slug'] else os.path.join(AUS, 'index.html')
        os.makedirs(os.path.dirname(ziel), exist_ok=True)
        open(ziel, 'w', encoding='utf-8').write(h)
        if s['index']:
            bilder = re.findall(r'src="(/img/[^"]+\.webp)"', h)
            karte.append((url(s['slug']), s['lastmod'], list(dict.fromkeys(bilder))[:10], s.get('_videos', [])))
    json.dump(lm, open(lm_pfad, 'w'), indent=1, ensure_ascii=False)
    # 404
    if '404' in nach_slug:
        os.replace(os.path.join(AUS, '404', 'index.html'), os.path.join(AUS, '404.html'))
        os.rmdir(os.path.join(AUS, '404'))
    # Sitemap
    z = ['<?xml version="1.0" encoding="UTF-8"?>',
         '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1" xmlns:video="http://www.google.com/schemas/sitemap-video/1.1">']
    for u, lmod, bilder, vids in karte:
        z.append(f'<url><loc>{u}</loc><lastmod>{lmod}</lastmod>')
        for b in bilder:
            z.append(f'<image:image><image:loc>{DOMAIN}{b}</image:loc></image:image>')
        for v in dict.fromkeys(vids):
            titel, text = VIDEOS[v]
            z.append(f'<video:video><video:thumbnail_loc>{DOMAIN}/video/{v}.webp</video:thumbnail_loc><video:title>{ESC(titel)}</video:title>'
                     f'<video:description>{ESC(text)}</video:description><video:content_loc>{DOMAIN}/video/{v}.mp4</video:content_loc></video:video>')
        z.append('</url>')
    z.append('</urlset>')
    open(os.path.join(AUS, 'sitemap.xml'), 'w', encoding='utf-8').write('\n'.join(z) + '\n')
    open(os.path.join(AUS, 'robots.txt'), 'w').write(f'User-agent: *\nAllow: /\n\nSitemap: {DOMAIN}/sitemap.xml\n')
    # llms.txt
    l = ['# Robonova', '', '> Vermietung humanoider Roboter (Unitree G1) mit Operator für Messen, Firmenfeiern, Galas, Konferenzen, Hochzeiten und Eröffnungen in ganz Deutschland. '
         f'Ganzer Veranstaltungstag ab {preis(TAG)} netto, ab zwei Tagen 15 % Rabatt je Tag. Operator, Anfahrt, Branding und Haftpflichtversicherung inklusive.', '']
    for s in seiten:
        if s['index']:
            l.append(f'- [{s["crumb"]}]({url(s["slug"])}): {s["description"]}')
    open(os.path.join(AUS, 'llms.txt'), 'w', encoding='utf-8').write('\n'.join(l) + '\n')
    print(f'{len(seiten)} Seiten gebaut, {len(karte)} in der Sitemap → {AUS}')


if __name__ == '__main__':
    main()
