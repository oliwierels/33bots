// The share picture of every page (og:image, 1200x630): a still of the page's own first screen, as the kit asks
// (system.md, Head). Serves site/ locally, shoots each page at 1200x630 and writes medien/share/<slug>.jpg.
// Run after a build, then build again so the pictures are copied into site/assets/share/.
const { chromium } = require('playwright');
const http = require('http'); const fs = require('fs'); const path = require('path');
const SITE = path.join(__dirname, '..', 'site'), OUT = path.join(__dirname, '..', 'medien', 'share');
const TYPES = { '.html': 'text/html', '.css': 'text/css', '.js': 'text/javascript', '.webp': 'image/webp', '.woff2': 'font/woff2', '.svg': 'image/svg+xml', '.png': 'image/png', '.mp4': 'video/mp4', '.ico': 'image/x-icon' };
const server = http.createServer((q, r) => {
  let p = decodeURIComponent(q.url.split('?')[0]); if (p.endsWith('/')) p += 'index.html';
  const f = path.join(SITE, p); if (!f.startsWith(SITE) || !fs.existsSync(f)) { r.writeHead(404); return r.end(); }
  r.writeHead(200, { 'Content-Type': TYPES[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r);
}).listen(8799, '127.0.0.1');
const pages = [];
(function walk(d, rel) { for (const e of fs.readdirSync(d, { withFileTypes: true })) {
  if (e.name === 'assets' || e.name.startsWith('.')) continue;
  if (e.isDirectory()) walk(path.join(d, e.name), rel + e.name + '/');
  else if (e.name === 'index.html') pages.push(rel);
  else if (e.name === '404.html') pages.push('404.html');
} })(SITE, '');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport: { width: 1200, height: 630 } });
  for (const rel of pages) {
    await p.goto('http://127.0.0.1:8799/' + rel, { waitUntil: 'networkidle' }); await p.waitForTimeout(1500);
    const slug = rel === '' ? 'start' : rel.replace(/\/$/, '').replace(/\.html$/, '');
    const out = path.join(OUT, slug + '.jpg'); fs.mkdirSync(path.dirname(out), { recursive: true });
    await p.screenshot({ path: out, type: 'jpeg', quality: 82 }); console.log('share', slug);
  }
  await b.close(); server.close();
})();
