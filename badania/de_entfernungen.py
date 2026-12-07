"""Straßenentfernung (km) von den Autobahn-Grenzübergängen Polen-Deutschland zu deutschen Städten.
Router: OSRM (router.project-osrm.org), kürzeste Fahrzeit-Route, Distanz in km. Ergebnis: JSON.
Bereits berechnete Städte aus der Ergebnisdatei bleiben unverändert; es werden nur neue berechnet.
Jede Stadt trägt ihr Bundesland (für die Gruppierung im Rechner)."""
import json, os, sys, time, urllib.request
UEBERGAENGE = {  # (lat, lon) auf der deutschen Seite der Grenzbrücke/Grenze
    "A4 Görlitz/Ludwigsdorf": (51.1747, 15.0186),
    "A15 Forst/Bademeusel": (51.7006, 14.7062),
    "A12 Frankfurt (Oder)/Świecko": (52.3255, 14.5868),
    "A11 Pomellen/Kołbaskowo": (53.3484, 14.3822),
}
L = {
 "Schleswig-Holstein": {"Kiel": (54.3233, 10.1228), "Lübeck": (53.8655, 10.6866), "Flensburg": (54.7937, 9.4469),
   "Neumünster": (54.0717, 9.9900), "Husum": (54.4858, 9.0524), "St. Peter-Ording": (54.3030, 8.6330),
   "Timmendorfer Strand": (53.9946, 10.7790)},
 "Hamburg": {"Hamburg": (53.5511, 9.9937)},
 "Mecklenburg-Vorpommern": {"Rostock": (54.0924, 12.0991), "Schwerin": (53.6355, 11.4012), "Stralsund": (54.3091, 13.0818),
   "Greifswald": (54.0865, 13.3923), "Neubrandenburg": (53.5570, 13.2610), "Wismar": (53.8925, 11.4650),
   "Güstrow": (53.7940, 12.1760), "Waren (Müritz)": (53.5160, 12.6800), "Binz (Rügen)": (54.4010, 13.6100),
   "Heringsdorf (Usedom)": (53.9550, 14.1660), "Warnemünde": (54.1760, 12.0850)},
 "Brandenburg": {"Potsdam": (52.3906, 13.0645), "Cottbus": (51.7563, 14.3329), "Frankfurt (Oder)": (52.3471, 14.5506),
   "Brandenburg an der Havel": (52.4125, 12.5316), "Eberswalde": (52.8333, 13.8167), "Schwedt/Oder": (53.0590, 14.2840),
   "Neuruppin": (52.9250, 12.8000), "Oranienburg": (52.7550, 13.2370), "Senftenberg": (51.5250, 14.0010),
   "Eisenhüttenstadt": (52.1450, 14.6400), "Lübben (Spreewald)": (51.9400, 13.8900)},
 "Berlin": {"Berlin": (52.5200, 13.4050)},
 "Sachsen": {"Dresden": (51.0504, 13.7373), "Leipzig": (51.3397, 12.3731), "Chemnitz": (50.8278, 12.9214), "Görlitz": (51.1529, 14.9870),
   "Zwickau": (50.7189, 12.4964), "Plauen": (50.4951, 12.1383), "Bautzen": (51.1814, 14.4239), "Freiberg": (50.9119, 13.3428),
   "Meißen": (51.1636, 13.4775), "Hoyerswerda": (51.4383, 14.2446), "Zittau": (50.8961, 14.8072)},
 "Sachsen-Anhalt": {"Magdeburg": (52.1205, 11.6276), "Halle (Saale)": (51.4969, 11.9688), "Dessau-Roßlau": (51.8333, 12.2333),
   "Lutherstadt Wittenberg": (51.8664, 12.6464), "Halberstadt": (51.8958, 11.0467), "Wernigerode": (51.8355, 10.7853),
   "Stendal": (52.6050, 11.8580), "Naumburg (Saale)": (51.1500, 11.8100)},
 "Thüringen": {"Erfurt": (50.9848, 11.0299), "Jena": (50.9272, 11.5892), "Weimar": (50.9795, 11.3235), "Gera": (50.8806, 12.0811),
   "Gotha": (50.9489, 10.7018), "Eisenach": (50.9807, 10.3152), "Suhl": (50.6091, 10.6927), "Nordhausen": (51.5050, 10.7910)},
 "Niedersachsen": {"Hannover": (52.3759, 9.7320), "Braunschweig": (52.2689, 10.5268), "Oldenburg": (53.1435, 8.2146),
   "Osnabrück": (52.2799, 8.0472), "Wolfsburg": (52.4227, 10.7865), "Göttingen": (51.5413, 9.9158), "Hildesheim": (52.1508, 9.9511),
   "Salzgitter": (52.1500, 10.3333), "Lüneburg": (53.2464, 10.4115), "Celle": (52.6226, 10.0805), "Goslar": (51.9059, 10.4289),
   "Wilhelmshaven": (53.5300, 8.1060), "Emden": (53.3670, 7.2060), "Cuxhaven": (53.8610, 8.6940), "Lingen (Ems)": (52.5230, 7.3170),
   "Stade": (53.6000, 9.4760)},
 "Bremen": {"Bremen": (53.0793, 8.8017), "Bremerhaven": (53.5396, 8.5809)},
 "Nordrhein-Westfalen": {"Köln": (50.9375, 6.9603), "Düsseldorf": (51.2277, 6.7735), "Dortmund": (51.5136, 7.4653), "Essen": (51.4556, 7.0116),
   "Duisburg": (51.4344, 6.7623), "Bochum": (51.4818, 7.2162), "Wuppertal": (51.2562, 7.1508), "Bielefeld": (52.0302, 8.5325),
   "Bonn": (50.7374, 7.0982), "Münster": (51.9607, 7.6261), "Aachen": (50.7753, 6.0839), "Gelsenkirchen": (51.5177, 7.0857),
   "Mönchengladbach": (51.1805, 6.4428), "Krefeld": (51.3388, 6.5853), "Leverkusen": (51.0459, 6.9840), "Hagen": (51.3671, 7.4633),
   "Hamm": (51.6739, 7.8150), "Paderborn": (51.7189, 8.7575), "Siegen": (50.8748, 8.0243), "Detmold": (51.9387, 8.8790),
   "Winterberg": (51.1950, 8.5330)},
 "Hessen": {"Frankfurt am Main": (50.1109, 8.6821), "Wiesbaden": (50.0782, 8.2398), "Darmstadt": (49.8728, 8.6512), "Kassel": (51.3127, 9.4797),
   "Gießen": (50.5841, 8.6784), "Marburg": (50.8021, 8.7667), "Fulda": (50.5558, 9.6808), "Hanau": (50.1264, 8.9283),
   "Bad Homburg": (50.2268, 8.6182)},
 "Rheinland-Pfalz": {"Mainz": (49.9929, 8.2473), "Koblenz": (50.3569, 7.5890), "Trier": (49.7490, 6.6371), "Kaiserslautern": (49.4447, 7.7690),
   "Ludwigshafen": (49.4774, 8.4452), "Worms": (49.6341, 8.3507), "Speyer": (49.3173, 8.4412), "Landau in der Pfalz": (49.1987, 8.1180)},
 "Saarland": {"Saarbrücken": (49.2402, 6.9969), "Saarlouis": (49.3133, 6.7516)},
 "Baden-Württemberg": {"Stuttgart": (48.7758, 9.1829), "Karlsruhe": (49.0069, 8.4037), "Mannheim": (49.4875, 8.4660), "Heidelberg": (49.3988, 8.6724),
   "Ulm": (48.4011, 9.9876), "Freiburg im Breisgau": (47.9990, 7.8421), "Pforzheim": (48.8922, 8.6947), "Heilbronn": (49.1427, 9.2109),
   "Reutlingen": (48.4914, 9.2043), "Tübingen": (48.5216, 9.0576), "Ludwigsburg": (48.8975, 9.1922), "Konstanz": (47.6603, 9.1758),
   "Friedrichshafen": (47.6500, 9.4800), "Ravensburg": (47.7810, 9.6120), "Baden-Baden": (48.7606, 8.2398), "Offenburg": (48.4708, 7.9408),
   "Villingen-Schwenningen": (48.0620, 8.4930), "Aalen": (48.8378, 10.0933), "Schwäbisch Hall": (49.1120, 9.7370), "Lörrach": (47.6156, 7.6614)},
 "Bayern": {"München": (48.1351, 11.5820), "Nürnberg": (49.4521, 11.0767), "Augsburg": (48.3705, 10.8978), "Regensburg": (49.0134, 12.1016),
   "Würzburg": (49.7913, 9.9534), "Ingolstadt": (48.7665, 11.4258), "Erlangen": (49.5897, 11.0039), "Fürth": (49.4771, 10.9887),
   "Bamberg": (49.8988, 10.9028), "Bayreuth": (49.9456, 11.5713), "Hof": (50.3135, 11.9128), "Coburg": (50.2612, 10.9627),
   "Schweinfurt": (50.0492, 10.2194), "Aschaffenburg": (49.9769, 9.1520), "Passau": (48.5665, 13.4312), "Landshut": (48.5442, 12.1469),
   "Straubing": (48.8810, 12.5730), "Weiden in der Oberpfalz": (49.6760, 12.1560), "Amberg": (49.4440, 11.8580), "Ansbach": (49.3000, 10.5720),
   "Rosenheim": (47.8561, 12.1289), "Kempten (Allgäu)": (47.7267, 10.3139), "Memmingen": (47.9867, 10.1814), "Lindau (Bodensee)": (47.5460, 9.6840),
   "Garmisch-Partenkirchen": (47.4921, 11.0958), "Berchtesgaden": (47.6310, 13.0010), "Oberstdorf": (47.4090, 10.2790)},
}
ziel = sys.argv[1]
alt = json.load(open(ziel, encoding="utf-8")) if os.path.exists(ziel) else {}
erg = {}
for land, staedte in L.items():
    for stadt, (la, lo) in staedte.items():
        if stadt in alt and alt[stadt].get("km"):
            erg[stadt] = dict(alt[stadt], land=land); continue
        beste = None
        for name, (gla, glo) in UEBERGAENGE.items():
            url = f"https://router.project-osrm.org/route/v1/driving/{glo},{gla};{lo},{la}?overview=false"
            km = None
            for versuch in range(4):
                try:
                    d = json.loads(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "entfernung-check"}), timeout=30).read())
                    km = d["routes"][0]["distance"] / 1000
                    break
                except Exception:
                    time.sleep(2 + versuch * 3)
            if km is not None and (beste is None or km < beste[0]):
                beste = (km, name)
            time.sleep(1.1)
        erg[stadt] = {"km": round(beste[0], 1) if beste else None, "uebergang": beste[1] if beste else None, "land": land}
        print(stadt, erg[stadt], flush=True)
json.dump(erg, open(ziel, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(len(erg), "Städte,", sum(1 for v in erg.values() if not v["km"]), "ohne Ergebnis")
