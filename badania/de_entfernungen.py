"""Straßenentfernung (km) von den Autobahn-Grenzübergängen Polen-Deutschland zu deutschen Städten.
Router: OSRM (router.project-osrm.org), kürzeste Fahrzeit-Route, Distanz in km. Ergebnis: JSON."""
import json, sys, time, urllib.request
UEBERGAENGE = {  # (lat, lon) auf der deutschen Seite der Grenzbrücke/Grenze
    "A4 Görlitz/Ludwigsdorf": (51.1747, 15.0186),
    "A15 Forst/Bademeusel": (51.7006, 14.7062),
    "A12 Frankfurt (Oder)/Świecko": (52.3255, 14.5868),
    "A11 Pomellen/Kołbaskowo": (53.3484, 14.3822),
}
STAEDTE = {
 "Aachen": (50.7753, 6.0839), "Augsburg": (48.3705, 10.8978), "Berlin": (52.5200, 13.4050), "Bielefeld": (52.0302, 8.5325),
 "Bochum": (51.4818, 7.2162), "Bonn": (50.7374, 7.0982), "Braunschweig": (52.2689, 10.5268), "Bremen": (53.0793, 8.8017),
 "Chemnitz": (50.8278, 12.9214), "Cottbus": (51.7563, 14.3329), "Darmstadt": (49.8728, 8.6512), "Dortmund": (51.5136, 7.4653),
 "Dresden": (51.0504, 13.7373), "Duisburg": (51.4344, 6.7623), "Düsseldorf": (51.2277, 6.7735), "Erfurt": (50.9848, 11.0299),
 "Essen": (51.4556, 7.0116), "Frankfurt am Main": (50.1109, 8.6821), "Frankfurt (Oder)": (52.3471, 14.5506),
 "Freiburg im Breisgau": (47.9990, 7.8421), "Görlitz": (51.1529, 14.9870), "Halle (Saale)": (51.4969, 11.9688),
 "Hamburg": (53.5511, 9.9937), "Hannover": (52.3759, 9.7320), "Heidelberg": (49.3988, 8.6724), "Ingolstadt": (48.7665, 11.4258),
 "Jena": (50.9272, 11.5892), "Karlsruhe": (49.0069, 8.4037), "Kassel": (51.3127, 9.4797), "Kiel": (54.3233, 10.1228),
 "Koblenz": (50.3569, 7.5890), "Köln": (50.9375, 6.9603), "Leipzig": (51.3397, 12.3731), "Lübeck": (53.8655, 10.6866),
 "Magdeburg": (52.1205, 11.6276), "Mainz": (49.9929, 8.2473), "Mannheim": (49.4875, 8.4660), "München": (48.1351, 11.5820),
 "Münster": (51.9607, 7.6261), "Nürnberg": (49.4521, 11.0767), "Oldenburg": (53.1435, 8.2146), "Osnabrück": (52.2799, 8.0472),
 "Potsdam": (52.3906, 13.0645), "Regensburg": (49.0134, 12.1016), "Rostock": (54.0924, 12.0991), "Saarbrücken": (49.2402, 6.9969),
 "Schwerin": (53.6355, 11.4012), "Stuttgart": (48.7758, 9.1829), "Ulm": (48.4011, 9.9876), "Wiesbaden": (50.0782, 8.2398),
 "Wolfsburg": (52.4227, 10.7865), "Würzburg": (49.7913, 9.9534), "Wuppertal": (51.2562, 7.1508),
}
erg = {}
for stadt, (la, lo) in STAEDTE.items():
    beste = None
    for name, (gla, glo) in UEBERGAENGE.items():
        url = f"https://router.project-osrm.org/route/v1/driving/{glo},{gla};{lo},{la}?overview=false"
        for versuch in range(4):
            try:
                d = json.loads(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "entfernung-check"}), timeout=30).read())
                km = d["routes"][0]["distance"] / 1000
                break
            except Exception as e:
                km = None; time.sleep(2 + versuch * 3)
        if km is not None and (beste is None or km < beste[0]):
            beste = (km, name)
        time.sleep(1.1)
    erg[stadt] = {"km": round(beste[0], 1) if beste else None, "uebergang": beste[1] if beste else None}
    print(stadt, erg[stadt], flush=True)
json.dump(erg, open(sys.argv[1], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
