/* NovaRobots: Barrierefreiheit, Kopf, Einblenden, Clips und der Roboter als 3D-Geist (alle Seiten).
   Ohne JS bleibt alles lesbar. Mit „Animationen anhalten“ oder prefers-reduced-motion steht alles still:
   dann bleibt das Standbild des Roboters, das genauso aussieht wie das erste Bild des 3D-Modells. */
const D = document, H = D.documentElement;
const SPEICHER = 'nv-a11y';
const sysRuhig = matchMedia('(prefers-reduced-motion: reduce)');
const ruhig = () => H.dataset.nvMotion === 'aus' || sysRuhig.matches;

/* ---------------------------------------------------------------- Barrierefreiheit */
const lies = () => { try { return JSON.parse(localStorage.getItem(SPEICHER) || '{}'); } catch { return {}; } };
const schreib = s => { try { localStorage.setItem(SPEICHER, JSON.stringify(s)); } catch { /* privat: nur für diese Seite */ } };
const GROESSEN = { '1': 1, '2': 1.15, '3': 1.3, '4': 1.5 };
function anwenden(s) {
  if (s.kontrast && s.kontrast !== 'hoch') delete s.kontrast; /* alte Einstellung „hell“ gibt es nicht mehr */
  H.style.setProperty('--nv-fs', GROESSEN[s.groesse || '1'] || 1);
  for (const [k, attr] of [['kontrast', 'nvKontrast'], ['motion', 'nvMotion'], ['links', 'nvLinks'], ['schrift', 'nvSchrift'], ['abstand', 'nvAbstand']]) {
    if (s[k]) H.dataset[attr] = s[k]; else delete H.dataset[attr];
  }
}
function panel() {
  const btn = D.querySelector('.nv-a11y-btn'); if (!btn) return;
  const s = lies();
  const box = D.createElement('div');
  box.className = 'nv-a11y'; box.id = 'nv-a11y'; box.hidden = true;
  box.setAttribute('role', 'dialog'); box.setAttribute('aria-labelledby', 'nv-a11y-h');
  const seg = (name, label, opts) => `<fieldset><legend>${label}</legend><div class="nv-seg" data-k="${name}">` +
    opts.map(([v, t, aria]) => `<button type="button" data-v="${v}" aria-pressed="false"${aria ? ` aria-label="${aria}"` : ''}>${t}</button>`).join('') + '</div></fieldset>';
  const tog = (name, an, label) => `<button type="button" class="nv-toggle" data-k="${name}" data-an="${an}" aria-pressed="false">${label}</button>`;
  box.innerHTML = `<button type="button" class="nv-a11y__close" aria-label="Schließen"><svg width="14" height="14" viewBox="0 0 14 14" aria-hidden="true"><path d="M2 2l10 10M12 2 2 12" stroke="currentColor" stroke-width="1.8"/></svg></button>
    <h2 id="nv-a11y-h">Barrierefreiheit</h2><p>Passen Sie die Seite an. Ihre Einstellungen bleiben auf diesem Gerät gespeichert.</p>
    ${seg('groesse', 'Schriftgröße', [['1', 'A', 'Normale Schrift'], ['2', 'A+', 'Etwas größere Schrift'], ['3', 'A++', 'Große Schrift'], ['4', 'A+++', 'Sehr große Schrift']])}
    ${seg('kontrast', 'Kontrast', [['', 'Standard'], ['hoch', 'Hoher Kontrast']])}
    <fieldset><legend>Lesen und Bewegung</legend><div class="nv-toggles">
      ${tog('motion', 'aus', 'Animationen und Videos anhalten')}
      ${tog('schrift', 'lesbar', 'Lesefreundliche Schrift')}
      ${tog('abstand', 'an', 'Mehr Zeilen- und Wortabstand')}
      ${tog('links', 'an', 'Links unterstreichen')}
    </div></fieldset>
    <div class="nv-a11y__foot"><button type="button" data-reset>Zurücksetzen</button></div>`;
  D.body.append(box);
  const sync = () => {
    box.querySelectorAll('.nv-seg').forEach(g => g.querySelectorAll('button').forEach(b =>
      b.setAttribute('aria-pressed', String((s[g.dataset.k] || (g.dataset.k === 'groesse' ? '1' : '')) === b.dataset.v))));
    box.querySelectorAll('.nv-toggle').forEach(b => b.setAttribute('aria-pressed', String(s[b.dataset.k] === b.dataset.an)));
  };
  const melde = () => D.dispatchEvent(new CustomEvent('nv:a11y'));
  const setze = (k, v) => { if (v) s[k] = v; else delete s[k]; anwenden(s); schreib(s); sync(); melde(); };
  box.addEventListener('click', e => {
    const b = e.target.closest('button'); if (!b) return;
    if (b.matches('.nv-a11y__close')) return zu(true);
    if (b.hasAttribute('data-reset')) { Object.keys(s).forEach(k => delete s[k]); anwenden(s); schreib(s); sync(); melde(); return; }
    const g = b.closest('.nv-seg');
    if (g) return setze(g.dataset.k, b.dataset.v);
    if (b.matches('.nv-toggle')) setze(b.dataset.k, s[b.dataset.k] === b.dataset.an ? '' : b.dataset.an);
  });
  const auf = () => { box.hidden = false; btn.setAttribute('aria-expanded', 'true'); box.querySelector('.nv-seg button')?.focus(); };
  const zu = fokus => { box.hidden = true; btn.setAttribute('aria-expanded', 'false'); if (fokus) btn.focus(); };
  btn.addEventListener('click', () => box.hidden ? auf() : zu(false));
  D.addEventListener('keydown', e => { if (e.key === 'Escape' && !box.hidden) zu(true); });
  D.addEventListener('click', e => { if (!box.hidden && !box.contains(e.target) && !btn.contains(e.target)) zu(false); });
  sync();
}

/* ---------------------------------------------------------------- Einblenden
   Nur Deckkraft, nichts verrutscht. Bei sehr hohen Fenstern (Vorschau, Suchmaschinen) sofort alles zeigen. */
function einblenden() {
  const ziele = [...D.querySelectorAll('[data-nv-reveal]')];
  const alle = () => ziele.forEach(z => z.classList.add('is-in'));
  if (!('IntersectionObserver' in window) || ruhig() || innerHeight > 1600) { alle(); return; }
  const io = new IntersectionObserver(es => es.forEach(e => {
    if (!e.isIntersecting) return;
    e.target.classList.add('is-in'); io.unobserve(e.target);
  }), { rootMargin: '0px 0px -4% 0px', threshold: 0.02 });
  ziele.forEach(z => { if (z.getBoundingClientRect().top < innerHeight) z.classList.add('is-in'); else io.observe(z); });
  addEventListener('resize', () => { if (innerHeight > 1600) alle(); }, { passive: true });
  addEventListener('scroll', () => ziele.forEach(z => { if (!z.classList.contains('is-in') && z.getBoundingClientRect().bottom < 0) z.classList.add('is-in'); }), { passive: true });
}

/* ---------------------------------------------------------------- Clips: spielen, wenn sie zu sehen sind */
const PLAY = '<svg viewBox="0 0 14 14" aria-hidden="true" fill="currentColor"><path d="M3 1.5v11l9.5-5.5z"/></svg>';
const PAUSE = '<svg viewBox="0 0 14 14" aria-hidden="true" fill="currentColor"><rect x="2" y="1" width="3.5" height="12"/><rect x="8.5" y="1" width="3.5" height="12"/></svg>';
function clips() {
  const figs = [...D.querySelectorAll('.nv-clip')]; if (!figs.length) return;
  const vids = figs.map(p => p.querySelector('video')).filter(Boolean);
  const io = new IntersectionObserver(es => es.forEach(e => {
    const v = e.target; if (v.dataset.nvUser === 'pause') return;
    if (e.isIntersecting && !ruhig()) { v.preload = 'auto'; v.play().catch(() => {}); } else v.pause();
  }), { threshold: .4 });
  vids.forEach(v => io.observe(v));
  figs.forEach(p => {
    const v = p.querySelector('video'), b = p.querySelector('.nv-clip__btn'); if (!v || !b) return;
    const zeig = () => { const lauf = !v.paused; b.setAttribute('aria-label', lauf ? 'Video anhalten' : 'Video abspielen'); b.innerHTML = lauf ? PAUSE : PLAY; };
    v.addEventListener('play', zeig); v.addEventListener('pause', zeig); zeig();
    b.addEventListener('click', () => { if (v.paused) { v.dataset.nvUser = ''; v.play().catch(() => {}); } else { v.dataset.nvUser = 'pause'; v.pause(); } });
  });
  D.addEventListener('nv:a11y', () => { if (ruhig()) vids.forEach(v => v.pause()); });
}

/* ---------------------------------------------------------------- Der Roboter als 3D-Geist
   Das Standbild ist sofort da. Das 3D-Modell (three.js, etwa 150 kB komprimiert, Modell 300 kB) lädt erst,
   wenn jemand die Seite benutzt (Maus, Scrollen, Tippen, Taste), nie bei „Animationen anhalten“, nie ohne WebGL.
   Sobald das erste Bild gezeichnet ist, ersetzt die Leinwand das Standbild: beide zeigen dieselbe Haltung. */
function roboter() {
  const box = D.querySelector('.nv-ghost'); if (!box) return;
  const cv = box.querySelector('canvas'); if (!cv) return;
  let gestartet = false, steuer = null;
  const webgl = () => { try { const c = D.createElement('canvas'); return !!(c.getContext('webgl2') || c.getContext('webgl')); } catch { return false; } };
  const start = async () => {
    if (gestartet || ruhig() || !webgl()) return;
    gestartet = true; weg();
    try {
      const { geist } = await import('/assets/nova/geist.js?v=__GEIST_V__');
      steuer = await geist(cv, { src: box.dataset.glb + '?v=__GEIST_V__', sofort: true, bereit: () => box.classList.add('is-live') });
    } catch (e) { box.classList.remove('is-live'); }
  };
  const ereignisse = ['pointermove', 'pointerdown', 'scroll', 'keydown', 'touchstart', 'wheel'];
  const los = () => start();
  const weg = () => ereignisse.forEach(n => removeEventListener(n, los));
  ereignisse.forEach(n => addEventListener(n, los, { passive: true, once: true }));
  D.addEventListener('nv:a11y', () => {
    if (!steuer) { if (!ruhig()) start(); return; }
    if (ruhig()) { steuer.stop(); box.classList.remove('is-live'); } else { steuer.weiter(); box.classList.add('is-live'); }
  });
}

/* ---------------------------------------------------------------- Start */
function los() {
  clearTimeout(window.__nvSafe);
  anwenden(lies());
  panel(); einblenden(); clips(); roboter();
}
if (D.readyState === 'loading') D.addEventListener('DOMContentLoaded', los); else los();
