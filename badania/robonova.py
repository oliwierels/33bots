"""Pobranie robonova.pl (struktura, nagłówki, menu, tekst, style) i stan domen robonova.de / robonova.pl (DNS, whois)."""
import json, re, sys, socket, subprocess, urllib.request, urllib.error, html
from urllib.parse import urljoin, urlparse
def get(u):
    try:
        r = urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) Chrome/120 Safari/537.36'}), timeout=30)
        return r.status, r.read().decode('utf-8', 'replace'), r.geturl()
    except urllib.error.HTTPError as e:
        return e.code, '', u
    except Exception as e:
        return 0, str(e), u
def opis(t, u):
    czyste = re.sub(r'<script.*?</script>|<style.*?</style>|<noscript.*?</noscript>', '', t, flags=re.S | re.I)
    nag = [(h, re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', x))).strip()) for h, x in re.findall(r'<(h[1-4])[^>]*>(.*?)</\1>', czyste, re.S | re.I)]
    linki = []
    for href, txt in re.findall(r'<a[^>]+href="([^"]+)"[^>]*>(.*?)</a>', t, re.S | re.I):
        a = urljoin(u, href)
        linki.append([a, re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', txt))).strip()[:60]])
    css = sorted(set(re.findall(r'#[0-9a-fA-F]{6}\b', t)))[:40]
    fonty = sorted(set(re.findall(r'font-family:\s*([^;"}]+)', t)))[:10] + sorted(set(re.findall(r'fonts.googleapis.com/css2?\?family=([^"&]+)', t)))
    return {'title': html.unescape((re.search(r'<title[^>]*>(.*?)</title>', t, re.S | re.I) or [0, ''])[1].strip()),
            'description': html.unescape((re.search(r'name="description"[^>]*content="([^"]*)"', t, re.I) or [0, ''])[1]),
            'lang': (re.search(r'<html[^>]+lang="([^"]+)"', t, re.I) or [0, ''])[1],
            'naglowki': nag[:80], 'linki': linki[:150], 'kolory': css, 'fonty': fonty,
            'skrypty': sorted(set(re.findall(r'<script[^>]+src="([^"]+)"', t)))[:30],
            'tekst': re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', czyste))).strip()[:9000]}
W = {}
for d in ['robonova.pl', 'www.robonova.pl', 'robonova.de', 'www.robonova.de', 'robonova.com', 'robonova.eu']:
    try: W['dns_' + d] = socket.gethostbyname(d)
    except Exception as e: W['dns_' + d] = 'brak: ' + str(e)
for d in ['robonova.de', 'robonova.pl', 'robonova.eu', 'robonova.com']:
    try: W['whois_' + d] = subprocess.run(['whois', d], capture_output=True, text=True, timeout=60).stdout[:2500]
    except Exception as e: W['whois_' + d] = str(e)
k, t, fin = get('https://robonova.pl/')
if k != 200: k, t, fin = get('http://robonova.pl/')
W['glowna'] = {'kod': k, 'koncowy': fin, **(opis(t, fin) if k == 200 else {'blad': t[:300]})}
if k == 200:
    host = urlparse(fin).netloc
    pod = []
    for a, _ in W['glowna']['linki']:
        p = urlparse(a)
        if p.netloc == host and p.path not in ('', '/') and a.split('#')[0] not in pod:
            pod.append(a.split('#')[0])
    W['podstrony'] = {}
    for a in pod[:14]:
        k2, t2, f2 = get(a)
        W['podstrony'][a] = {'kod': k2, **(opis(t2, f2) if k2 == 200 else {})}
        W['podstrony'][a].pop('linki', None)
    for x in ['robots.txt', 'sitemap.xml']:
        W[x] = get(urljoin(fin, '/' + x))[1][:3000]
k, t, fin = get('https://robonova.de/')
W['de'] = {'kod': k, 'koncowy': fin, 'title': (re.search(r'<title[^>]*>(.*?)</title>', t, re.S | re.I) or [0, ''])[1][:200] if k == 200 else t[:200]}
json.dump(W, open(sys.argv[1], 'w'), ensure_ascii=False, indent=1)
print('gotowe', W['glowna'].get('kod'), W['de'])
