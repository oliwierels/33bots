"""Pobiera stronę kalkulatora robonova.pl i wszystkie jej skrypty (tylko odczyt)."""
import re, sys, urllib.request, pathlib
out = pathlib.Path(sys.argv[1]); out.mkdir(parents=True, exist_ok=True)
def get(u):
    req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"})
    return urllib.request.urlopen(req, timeout=30).read()
for u in ["https://robonova.pl/kalkulator/", "https://robonova.pl/cennik/", "https://robonova.pl/"]:
    try:
        h = get(u).decode("utf-8", "replace")
    except Exception as e:
        print(u, e); continue
    name = u.rstrip("/").split("/")[-1] or "glowna"
    (out / f"{name}.html").write_text(h, encoding="utf-8")
    for src in set(re.findall(r'src="([^"]+\.js)"', h)):
        full = src if src.startswith("http") else "https://robonova.pl" + ("" if src.startswith("/") else "/") + src
        try:
            (out / full.split("/")[-1]).write_bytes(get(full)); print("js", full)
        except Exception as e:
            print(full, e)
print("ok")
