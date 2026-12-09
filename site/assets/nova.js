/* NovaRobots, Bewegung und Barrierefreiheit (alle Seiten).
   Ohne JS bleibt alles lesbar; mit „Animationen aus“ oder prefers-reduced-motion steht alles still. */
const D = document, H = D.documentElement;
const SPEICHER = 'nv-a11y';
const sysRuhig = matchMedia('(prefers-reduced-motion: reduce)');
const ruhig = () => H.dataset.nvMotion === 'aus' || sysRuhig.matches;
const fein = matchMedia('(hover: hover) and (pointer: fine)');
const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
const raf = fn => requestAnimationFrame(fn);

/* ---------------------------------------------------------------- Barrierefreiheit */
const lies = () => { try { return JSON.parse(localStorage.getItem(SPEICHER) || '{}'); } catch { return {}; } };
const schreib = s => { try { localStorage.setItem(SPEICHER, JSON.stringify(s)); } catch { /* privat: nur für diese Seite */ } };
const GROESSEN = { '1': 1, '2': 1.15, '3': 1.3, '4': 1.5 };
function anwenden(s) {
  H.style.setProperty('--nv-fs', GROESSEN[s.groesse || '1'] || 1);
  for (const [k, attr] of [['kontrast', 'nvKontrast'], ['motion', 'nvMotion'], ['links', 'nvLinks'], ['schrift', 'nvSchrift'], ['abstand', 'nvAbstand']]) {
    if (s[k]) H.dataset[attr] = s[k]; else delete H.dataset[attr];
  }
}
function panel() {
  const s = lies();
  const btn = D.createElement('button');
  btn.className = 'nv-a11y-btn'; btn.type = 'button';
  btn.setAttribute('aria-label', 'Barrierefreiheit: Schrift, Kontrast und Bewegung einstellen');
  btn.setAttribute('aria-expanded', 'false'); btn.setAttribute('aria-controls', 'nv-a11y');
  btn.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true" fill="currentColor"><circle cx="12" cy="4.2" r="2.2"/><path d="M4 7.6c2.7.8 5.3 1.2 8 1.2s5.3-.4 8-1.2l.5 1.9c-2.2.7-4.4 1.1-6.6 1.3V14l2.2 7.4-1.9.6L12 15.3 9.8 22l-1.9-.6L10.1 14v-3.2C7.9 10.6 5.7 10.2 3.5 9.5z"/></svg>';
  const box = D.createElement('div');
  box.className = 'nv-a11y'; box.id = 'nv-a11y'; box.hidden = true;
  box.setAttribute('role', 'dialog'); box.setAttribute('aria-labelledby', 'nv-a11y-h');
  const seg = (name, label, opts) => `<fieldset><legend>${label}</legend><div class="nv-seg" data-k="${name}">` +
    opts.map(([v, t, aria]) => `<button type="button" data-v="${v}" aria-pressed="false"${aria ? ` aria-label="${aria}"` : ''}>${t}</button>`).join('') + '</div></fieldset>';
  const tog = (name, an, label) => `<button type="button" class="nv-toggle" data-k="${name}" data-an="${an}" aria-pressed="false">${label}</button>`;
  box.innerHTML = `<button type="button" class="nv-a11y__close" aria-label="Schließen"><svg width="14" height="14" viewBox="0 0 14 14" aria-hidden="true"><path d="M2 2l10 10M12 2 2 12" stroke="currentColor" stroke-width="1.8" stroke-linecap="round"/></svg></button>
    <h2 id="nv-a11y-h">Barrierefreiheit</h2><p>Passen Sie die Seite an. Die Einstellung bleibt auf diesem Gerät gespeichert.</p>
    ${seg('groesse', 'Schriftgröße', [['1', 'A', 'Normale Schrift'], ['2', 'A+', 'Größere Schrift'], ['3', 'A++', 'Große Schrift'], ['4', 'A+++', 'Sehr große Schrift']])}
    ${seg('kontrast', 'Farben und Kontrast', [['', 'Standard'], ['hoch', 'Hoher Kontrast'], ['hell', 'Hell']])}
    <fieldset><legend>Lesen und Bewegung</legend><div class="nv-toggles">
      ${tog('motion', 'aus', 'Animationen und Videos anhalten')}
      ${tog('schrift', 'lesbar', 'Lesefreundliche Schrift')}
      ${tog('abstand', 'an', 'Mehr Zeilen- und Wortabstand')}
      ${tog('links', 'an', 'Links unterstreichen')}
    </div></fieldset>
    <div class="nv-a11y__foot"><button type="button" data-reset>Zurücksetzen</button></div>`;
  D.body.append(btn, box);
  const sync = () => {
    box.querySelectorAll('.nv-seg').forEach(g => g.querySelectorAll('button').forEach(b =>
      b.setAttribute('aria-pressed', String((s[g.dataset.k] || (g.dataset.k === 'groesse' ? '1' : '')) === b.dataset.v))));
    box.querySelectorAll('.nv-toggle').forEach(b => b.setAttribute('aria-pressed', String(s[b.dataset.k] === b.dataset.an)));
  };
  const setze = (k, v) => { if (v) s[k] = v; else delete s[k]; anwenden(s); schreib(s); sync(); D.dispatchEvent(new CustomEvent('nv:a11y')); };
  box.addEventListener('click', e => {
    const b = e.target.closest('button'); if (!b) return;
    if (b.matches('.nv-a11y__close')) return zu(true);
    if (b.hasAttribute('data-reset')) { Object.keys(s).forEach(k => delete s[k]); anwenden(s); schreib(s); sync(); D.dispatchEvent(new CustomEvent('nv:a11y')); return; }
    const g = b.closest('.nv-seg');
    if (g) return setze(g.dataset.k, b.dataset.v);
    if (b.matches('.nv-toggle')) setze(b.dataset.k, s[b.dataset.k] === b.dataset.an ? '' : b.dataset.an);
  });
  const auf = () => { box.hidden = false; btn.setAttribute('aria-expanded', 'true'); box.querySelector('.nv-seg button')?.focus(); };
  const zu = (fokus) => { box.hidden = true; btn.setAttribute('aria-expanded', 'false'); if (fokus) btn.focus(); };
  btn.addEventListener('click', () => box.hidden ? auf() : zu(false));
  D.addEventListener('keydown', e => { if (e.key === 'Escape' && !box.hidden) zu(true); });
  D.addEventListener('click', e => { if (!box.hidden && !box.contains(e.target) && !btn.contains(e.target)) zu(false); });
  sync();
}

/* ---------------------------------------------------------------- Kopf */
function kopf() {
  const nav = D.querySelector('.nav'); if (!nav) return;
  const set = () => nav.classList.toggle('is-scrolled', scrollY > 24);
  set(); addEventListener('scroll', set, { passive: true });
}

/* ---------------------------------------------------------------- Einblenden
   Nur Deckkraft, nichts verrutscht. Bei sehr hohen Fenstern (Vorschau, Suchmaschinen) sofort alles zeigen. */
function einblenden() {
  const ziele = [...D.querySelectorAll('[data-nv-reveal], main > .section')];
  const alle = () => ziele.forEach(z => z.classList.add('is-in'));
  if (!('IntersectionObserver' in window) || ruhig() || innerHeight > 1600) { alle(); return; }
  const io = new IntersectionObserver(es => es.forEach(e => {
    if (!e.isIntersecting) return;
    e.target.classList.add('is-in'); io.unobserve(e.target);
  }), { rootMargin: '0px 0px -6% 0px', threshold: 0.05 });
  ziele.forEach(z => {
    if (z.getBoundingClientRect().top < innerHeight) z.classList.add('is-in'); else io.observe(z);
  });
  addEventListener('resize', () => { if (innerHeight > 1600) alle(); }, { passive: true });
  /* Sicherheitsnetz: was über dem sichtbaren Bereich liegt, ist immer zu sehen */
  addEventListener('scroll', () => ziele.forEach(z => { if (!z.classList.contains('is-in') && z.getBoundingClientRect().bottom < 0) z.classList.add('is-in'); }), { passive: true });
}

/* ---------------------------------------------------------------- Hero */
function hero() {
  const h = D.querySelector('.nv-hero'); if (!h) return;
  raf(() => raf(() => h.classList.add('is-ready')));
  const rotor = h.querySelector('.nv-rotor');
  if (rotor) {
    const spans = [...rotor.children]; let i = 0;
    rotor.classList.add('is-live'); spans[0].classList.add('is-on');
    setInterval(() => {
      if (ruhig() || D.hidden) return;
      spans[i].classList.remove('is-on'); i = (i + 1) % spans.length; spans[i].classList.add('is-on');
    }, 3200);
  }
  const cv = h.querySelector('.nv-holo canvas');
  const spaeter = () => (window.requestIdleCallback || (f => setTimeout(f, 200)))(() => holo(cv), { timeout: 1500 });
  if (D.readyState === 'complete') spaeter(); else addEventListener('load', spaeter, { once: true });
}

/* Der Roboter aus Licht: Punkte aus seiner Silhouette finden ruhig zusammen und weichen dem Zeiger sanft aus.
   Sparsam: Farben in wenigen Stufen vorbereitet (kein Text je Punkt), auf kleinen Geräten jeder zweite Punkt,
   nach dem Zusammensetzen 30 Bilder pro Sekunde, Pause außerhalb des Bildschirms; Start erst nach dem Laden. */
async function holo(cv) {
  if (!cv) return;
  let daten;
  try { daten = new DataView(await (await fetch(cv.dataset.src)).arrayBuffer()); } catch { return; }
  const ALLE = daten.getUint16(0, true), BW = daten.getUint16(2, true), BH = daten.getUint16(4, true);
  const klein = innerWidth < 760 || (navigator.hardwareConcurrency || 8) <= 4;
  const schritt = klein ? 2 : 1, N = Math.floor(ALLE / schritt);
  const px = new Float32Array(N * 2), ziel = new Float32Array(N * 2), vel = new Float32Array(N * 2), verz = new Float32Array(N);
  const roh = new Float32Array(N * 2), groesseP = new Float32Array(N), stufe = new Uint8Array(N);
  const STUFEN = 6, FARBEN = [];
  for (let k = 0; k < STUFEN; k++) FARBEN.push(`rgba(225,232,245,${(.3 + .7 * k / (STUFEN - 1)) * .82})`);
  const BLAU = 'rgba(110,180,255,.95)';
  for (let i = 0; i < N; i++) {
    const o = 6 + i * schritt * 6;
    roh[i * 2] = daten.getUint16(o, true) / 64 / BW; roh[i * 2 + 1] = daten.getUint16(o + 2, true) / 64 / BH;
    const hell = daten.getUint8(o + 4) / 255, glow = daten.getUint8(o + 5);
    stufe[i] = glow ? STUFEN : Math.round(hell * (STUFEN - 1));
    groesseP[i] = (glow ? 1.8 : 1.2 + hell * .55) * (klein ? 1.25 : 1);
    verz[i] = roh[i * 2 + 1] * .9 + Math.random() * .35;
  }
  /* Reihenfolge nach Farbstufe: so wechselt die Farbe nur wenige Male je Bild */
  const ordnung = Array.from({ length: N }, (_, i) => i).sort((x, y) => stufe[x] - stufe[y]);
  const ctx = cv.getContext('2d'); let w, h, dpr, ox, oy, sichtbar = true, start = 0, maus = { x: -9999, y: -9999 }, letztes = 0, fertig = false;
  const groesse = () => {
    dpr = Math.min(klein ? 1.25 : 1.5, devicePixelRatio || 1); w = cv.clientWidth; h = cv.clientHeight;
    cv.width = w * dpr; cv.height = h * dpr; ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    const hoehe = h * .9, breite = hoehe * BW / BH;
    ox = (w - breite) / 2; oy = h * .04;
    for (let i = 0; i < N; i++) { ziel[i * 2] = ox + roh[i * 2] * breite; ziel[i * 2 + 1] = oy + roh[i * 2 + 1] * hoehe; }
  };
  groesse();
  const verteilen = () => {
    for (let i = 0; i < N; i++) {
      const a = Math.random() * 6.28, r = (Math.random() * .6 + .5) * Math.max(w, h);
      px[i * 2] = ruhig() ? ziel[i * 2] : w / 2 + Math.cos(a) * r; px[i * 2 + 1] = ruhig() ? ziel[i * 2 + 1] : h / 2 + Math.sin(a) * r;
    }
  };
  verteilen();
  const male = t => {
    const zeit = (t - start) / 1000, still = ruhig();
    ctx.clearRect(0, 0, w, h);
    const dreh = still ? 1 : 1 + Math.sin(zeit * .3) * .025, cx = w / 2, welle = still ? 0 : zeit * .9;
    let alleDa = true, aktuelleStufe = -1;
    for (let n = 0; n < N; n++) {
      const i = ordnung[n], j = i * 2;
      const tx = cx + (ziel[j] - cx) * dreh, ty = ziel[j + 1] + (still ? 0 : Math.sin(welle + ziel[j + 1] * .02) * .8);
      const p = still ? 1 : clamp((zeit - verz[i] * 1.2) / 1.6, 0, 1);
      if (p < 1) {
        alleDa = false;
        const e = 1 - Math.pow(1 - p, 3);
        px[j] += (tx - px[j]) * (.02 + e * .16); px[j + 1] += (ty - px[j + 1]) * (.02 + e * .16);
      } else {
        const dx = px[j] - maus.x, dy = px[j + 1] - maus.y, d2 = dx * dx + dy * dy;
        if (d2 < 9000) { const f = (9000 - d2) / 9000 * 1.6; vel[j] += dx * f / 60; vel[j + 1] += dy * f / 60; }
        vel[j] += (tx - px[j]) * .06; vel[j + 1] += (ty - px[j + 1]) * .06;
        vel[j] *= .78; vel[j + 1] *= .78; px[j] += vel[j]; px[j + 1] += vel[j + 1];
      }
      if (stufe[i] !== aktuelleStufe) { aktuelleStufe = stufe[i]; ctx.fillStyle = aktuelleStufe === STUFEN ? BLAU : FARBEN[aktuelleStufe]; }
      const s = groesseP[i];
      ctx.fillRect(px[j] - s / 2, px[j + 1] - s / 2, s, s);
    }
    fertig = alleDa;
  };
  const loop = t => {
    if (!sichtbar) return;
    if (!start) start = t;
    /* nach dem Zusammensetzen genügen 30 Bilder pro Sekunde */
    if (!fertig || t - letztes > 32) { male(t); letztes = t; }
    if (!ruhig()) raf(loop);
  };
  addEventListener('resize', () => { groesse(); if (ruhig()) verteilen(); male(performance.now()); });
  const r = () => cv.getBoundingClientRect();
  if (fein.matches) {
    cv.parentElement.addEventListener('pointermove', e => { const b = r(); maus.x = e.clientX - b.left; maus.y = e.clientY - b.top; }, { passive: true });
    cv.parentElement.addEventListener('pointerleave', () => { maus.x = maus.y = -9999; });
  }
  new IntersectionObserver(([e]) => { const war = sichtbar; sichtbar = e.isIntersecting; if (sichtbar && !war) raf(loop); }).observe(cv);
  D.addEventListener('nv:a11y', () => { if (ruhig()) { for (let i = 0; i < N * 2; i++) px[i] = ziel[i]; } raf(loop); });
  raf(loop);
}

/* ---------------------------------------------------------------- Clips: spielen, wenn sie zu sehen sind */
function clips() {
  const figs = [...D.querySelectorAll('.nv-phone')]; if (!figs.length) return;
  const vids = figs.map(p => p.querySelector('video')).filter(Boolean);
  const io = new IntersectionObserver(es => es.forEach(e => {
    const v = e.target; if (v.dataset.nvUser === 'pause') return;
    if (e.isIntersecting && !ruhig()) { v.preload = 'auto'; v.play().catch(() => {}); } else v.pause();
  }), { threshold: .4 });
  vids.forEach(v => io.observe(v));
  figs.forEach(p => {
    const v = p.querySelector('video'), b = p.querySelector('.nv-phone__pause'); if (!v || !b) return;
    const zeig = () => { const lauf = !v.paused; b.setAttribute('aria-label', lauf ? 'Video anhalten' : 'Video abspielen');
      b.innerHTML = lauf ? '<svg viewBox="0 0 14 14" aria-hidden="true" fill="currentColor"><rect x="2" y="1" width="3.5" height="12" rx="1"/><rect x="8.5" y="1" width="3.5" height="12" rx="1"/></svg>'
        : '<svg viewBox="0 0 14 14" aria-hidden="true" fill="currentColor"><path d="M3 1.5v11l9.5-5.5z"/></svg>'; };
    v.addEventListener('play', zeig); v.addEventListener('pause', zeig); zeig();
    b.addEventListener('click', () => { if (v.paused) { v.dataset.nvUser = ''; v.play().catch(() => {}); } else { v.dataset.nvUser = 'pause'; v.pause(); } });
  });
  D.addEventListener('nv:a11y', () => { if (ruhig()) vids.forEach(v => v.pause()); });
}

/* ---------------------------------------------------------------- Start */
function los() {
  clearTimeout(window.__nvSafe);
  anwenden(lies());
  panel(); kopf(); einblenden(); hero(); clips();
}
if (D.readyState === 'loading') D.addEventListener('DOMContentLoaded', los); else los();
