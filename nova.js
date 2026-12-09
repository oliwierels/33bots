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

/* ---------------------------------------------------------------- Einblenden */
function einblenden() {
  const ziele = [...D.querySelectorAll('[data-nv-reveal], main > .section')];
  if (!('IntersectionObserver' in window) || ruhig()) { ziele.forEach(z => z.classList.add('is-in')); return; }
  const io = new IntersectionObserver(es => es.forEach(e => {
    if (!e.isIntersecting) return;
    e.target.classList.add('is-in'); io.unobserve(e.target);
    e.target.querySelectorAll?.('.nv-eyebrow').forEach(mischen);
    if (e.target.matches('.nv-eyebrow')) mischen(e.target);
  }), { rootMargin: '0px 0px -12% 0px', threshold: 0.08 });
  ziele.forEach(z => io.observe(z));
}

/* Buchstaben mischen sich und finden ihren Platz (Etiketten über den Überschriften) */
function mischen(el) {
  if (el.dataset.nvMixed || ruhig()) return; el.dataset.nvMixed = '1';
  const ziel = el.textContent; const zeichen = 'ABCDEFGHJKLMNOPQRSTUVWXYZ0123456789#/+*';
  el.setAttribute('aria-label', ziel);
  let f = 0; const n = ziel.length;
  const tick = () => {
    f++;
    el.textContent = [...ziel].map((c, i) => (c === ' ' || i < f / 1.6) ? c : zeichen[(Math.random() * zeichen.length) | 0]).join('');
    if (f / 1.6 < n) raf(tick); else el.textContent = ziel;
  };
  tick();
}

/* ---------------------------------------------------------------- Zahlen zählen hoch */
function zaehler() {
  const els = D.querySelectorAll('[data-nv-count]'); if (!els.length) return;
  const fmt = n => n.toLocaleString('de-DE');
  const los = el => {
    const ziel = parseFloat(el.dataset.nvCount), dez = (el.dataset.nvCount.split(/[.,]/)[1] || '').length;
    const vor = el.dataset.nvPre || '', nach = el.dataset.nvSuf || '';
    if (ruhig()) { el.textContent = vor + (dez ? ziel.toFixed(dez).replace('.', ',') : fmt(ziel)) + nach; return; }
    const t0 = performance.now(), dur = 1600;
    const step = t => { const p = clamp((t - t0) / dur, 0, 1), e = 1 - Math.pow(1 - p, 4), v = ziel * e;
      el.textContent = vor + (dez ? v.toFixed(dez).replace('.', ',') : fmt(Math.round(v))) + nach; if (p < 1) raf(step); };
    raf(step);
  };
  const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { los(e.target); io.unobserve(e.target); } }), { threshold: .6 });
  els.forEach(el => io.observe(el));
}

/* ---------------------------------------------------------------- Hero */
function hero() {
  const h = D.querySelector('.nv-hero'); if (!h) return;
  raf(() => raf(() => h.classList.add('is-ready')));
  const rotor = h.querySelector('.nv-rotor');
  if (rotor) {
    const spans = [...rotor.children]; let i = 0;
    spans[0].classList.add('is-on');
    setInterval(() => {
      if (ruhig() || D.hidden) return;
      spans[i].classList.remove('is-on'); spans[i].classList.add('is-out');
      const alt = spans[i]; setTimeout(() => alt.classList.remove('is-out'), 800);
      i = (i + 1) % spans.length; spans[i].classList.add('is-on');
    }, 2400);
  }
  himmel(h.querySelector('.nv-hero__sky canvas'));
  holo(h.querySelector('.nv-holo canvas'));
  magnet(h.querySelectorAll('.nv-hero__cta .btn--primary'));
}

/* Sternenhimmel mit Sternschnuppen */
function himmel(cv) {
  if (!cv) return;
  const ctx = cv.getContext('2d'); let w, hgt, dpr, sterne = [], schnuppe = null, an = true, mx = 0, my = 0;
  const groesse = () => {
    dpr = Math.min(2, devicePixelRatio || 1); w = cv.clientWidth; hgt = cv.clientHeight;
    cv.width = w * dpr; cv.height = hgt * dpr; ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    const n = Math.round(w * hgt / 5200);
    sterne = Array.from({ length: n }, () => ({ x: Math.random() * w, y: Math.random() * hgt, z: Math.random() * .9 + .1, p: Math.random() * 6.28 }));
  };
  const male = t => {
    ctx.clearRect(0, 0, w, hgt);
    for (const s of sterne) {
      const a = ruhig() ? .6 * s.z : (.35 + .65 * (Math.sin(t / 900 + s.p) * .5 + .5)) * s.z;
      const x = (s.x + mx * s.z * 14 + (ruhig() ? 0 : t * .004 * s.z)) % w, y = s.y + my * s.z * 10;
      ctx.fillStyle = `rgba(${200 + 55 * s.z | 0},${225 + 30 * s.z | 0},255,${a})`;
      ctx.fillRect(x, y, s.z * 1.6, s.z * 1.6);
    }
    if (!ruhig()) {
      if (!schnuppe && Math.random() < .004) schnuppe = { x: Math.random() * w * .8 + w * .2, y: Math.random() * hgt * .4, l: 0 };
      if (schnuppe) {
        schnuppe.l += 1;
        const x = schnuppe.x - schnuppe.l * 9, y = schnuppe.y + schnuppe.l * 4;
        const g = ctx.createLinearGradient(x, y, x + 120, y - 54);
        g.addColorStop(0, 'rgba(180,240,255,.9)'); g.addColorStop(1, 'rgba(180,240,255,0)');
        ctx.strokeStyle = g; ctx.lineWidth = 1.2; ctx.beginPath(); ctx.moveTo(x, y); ctx.lineTo(x + 120, y - 54); ctx.stroke();
        if (schnuppe.l > 40) schnuppe = null;
      }
    }
  };
  const loop = t => { if (an) { male(t); if (!ruhig()) raf(loop); } };
  groesse(); addEventListener('resize', () => { groesse(); male(performance.now()); });
  if (fein.matches) addEventListener('pointermove', e => { mx = e.clientX / innerWidth - .5; my = e.clientY / innerHeight - .5; }, { passive: true });
  new IntersectionObserver(([e]) => { const war = an; an = e.isIntersecting; if (an && !war) raf(loop); }).observe(cv);
  D.addEventListener('nv:a11y', () => raf(loop));
  raf(loop);
}

/* Der Roboter aus Licht: 4.600 Punkte aus seiner Silhouette fliegen zusammen und weichen dem Zeiger aus */
async function holo(cv) {
  if (!cv) return;
  let daten;
  try { daten = new DataView(await (await fetch(cv.dataset.src)).arrayBuffer()); } catch { return; }
  const N = daten.getUint16(0, true), BW = daten.getUint16(2, true), BH = daten.getUint16(4, true);
  const px = new Float32Array(N * 2), ziel = new Float32Array(N * 2), vel = new Float32Array(N * 2), hell = new Float32Array(N), glow = new Uint8Array(N), verz = new Float32Array(N);
  const roh = new Float32Array(N * 2);
  for (let i = 0; i < N; i++) {
    const o = 6 + i * 6;
    roh[i * 2] = daten.getUint16(o, true) / 64 / BW; roh[i * 2 + 1] = daten.getUint16(o + 2, true) / 64 / BH;
    hell[i] = daten.getUint8(o + 4) / 255; glow[i] = daten.getUint8(o + 5); verz[i] = roh[i * 2 + 1] * .9 + Math.random() * .35;
  }
  const ctx = cv.getContext('2d'); let w, h, dpr, sk, ox, oy, sichtbar = true, start = performance.now(), maus = { x: -9999, y: -9999 };
  const groesse = () => {
    dpr = Math.min(2, devicePixelRatio || 1); w = cv.clientWidth; h = cv.clientHeight;
    cv.width = w * dpr; cv.height = h * dpr; ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    const hoehe = h * .9; sk = hoehe; const breite = hoehe * BW / BH;
    ox = (w - breite) / 2; oy = h * .04;
    for (let i = 0; i < N; i++) { ziel[i * 2] = ox + roh[i * 2] * breite; ziel[i * 2 + 1] = oy + roh[i * 2 + 1] * hoehe; }
  };
  groesse();
  for (let i = 0; i < N; i++) {
    const a = Math.random() * 6.28, r = (Math.random() * .6 + .5) * Math.max(w, h);
    px[i * 2] = w / 2 + Math.cos(a) * r; px[i * 2 + 1] = h / 2 + Math.sin(a) * r;
    if (ruhig()) { px[i * 2] = ziel[i * 2]; px[i * 2 + 1] = ziel[i * 2 + 1]; }
  }
  const male = t => {
    const zeit = (t - start) / 1000, still = ruhig();
    ctx.clearRect(0, 0, w, h);
    ctx.globalCompositeOperation = 'lighter';
    const dreh = still ? 1 : 1 + Math.sin(zeit * .45) * .05, cx = w / 2;
    const scan = still ? -1 : ((zeit * .22) % 1.3) * h - h * .1;
    for (let i = 0; i < N; i++) {
      const j = i * 2;
      let tx = cx + (ziel[j] - cx) * dreh, ty = ziel[j + 1] + (still ? 0 : Math.sin(zeit * 1.4 + ziel[j + 1] * .02) * 1.2);
      const p = still ? 1 : clamp((zeit - verz[i] * 1.6) / 1.4, 0, 1);
      if (p < 1) {
        const e = 1 - Math.pow(1 - p, 3);
        px[j] += (tx - px[j]) * (.02 + e * .16); px[j + 1] += (ty - px[j + 1]) * (.02 + e * .16);
      } else {
        const dx = px[j] - maus.x, dy = px[j + 1] - maus.y, d2 = dx * dx + dy * dy;
        if (d2 < 9000) { const f = (9000 - d2) / 9000 * 3.2; vel[j] += dx * f / 60; vel[j + 1] += dy * f / 60; }
        vel[j] += (tx - px[j]) * .06; vel[j + 1] += (ty - px[j + 1]) * .06;
        vel[j] *= .78; vel[j + 1] *= .78; px[j] += vel[j]; px[j + 1] += vel[j + 1];
      }
      const naheScan = scan > 0 ? Math.max(0, 1 - Math.abs(px[j + 1] - scan) / 26) : 0;
      const a = (.35 + hell[i] * .65) * (p < 1 ? .4 + p * .6 : 1);
      if (glow[i]) ctx.fillStyle = `rgba(80,230,255,${Math.min(1, a + .35)})`;
      else ctx.fillStyle = `rgba(${170 + 85 * naheScan | 0},${205 + 50 * naheScan | 0},255,${Math.min(1, a * .85 + naheScan * .6)})`;
      const s = (glow[i] ? 1.9 : 1.25 + hell[i] * .6) * (1 + naheScan * .8);
      ctx.fillRect(px[j] - s / 2, px[j + 1] - s / 2, s, s);
    }
    ctx.globalCompositeOperation = 'source-over';
  };
  const loop = t => { if (!sichtbar) return; male(t); if (!ruhig()) raf(loop); };
  addEventListener('resize', () => { groesse(); male(performance.now()); });
  const r = () => cv.getBoundingClientRect();
  if (fein.matches) {
    cv.parentElement.addEventListener('pointermove', e => { const b = r(); maus.x = e.clientX - b.left; maus.y = e.clientY - b.top; }, { passive: true });
    cv.parentElement.addEventListener('pointerleave', () => { maus.x = maus.y = -9999; });
  }
  new IntersectionObserver(([e]) => { const war = sichtbar; sichtbar = e.isIntersecting; if (sichtbar && !war) raf(loop); }).observe(cv);
  D.addEventListener('nv:a11y', () => { if (ruhig()) { for (let i = 0; i < N * 2; i++) px[i] = ziel[i]; } raf(loop); });
  raf(loop);
}

/* Knöpfe, die leicht zum Zeiger gezogen werden */
function magnet(btns) {
  if (!fein.matches) return;
  btns.forEach(b => {
    b.addEventListener('pointermove', e => { if (ruhig()) return; const r = b.getBoundingClientRect();
      b.style.transform = `translate(${(e.clientX - r.left - r.width / 2) * .18}px, ${(e.clientY - r.top - r.height / 2) * .28}px)`; });
    b.addEventListener('pointerleave', () => { b.style.transform = ''; });
  });
}

/* ---------------------------------------------------------------- Showreel */
function showreel() {
  const st = D.querySelector('.nv-reel__stage'); if (!st) return;
  const phones = [...st.querySelectorAll('.nv-phone')];
  const vids = phones.map(p => p.querySelector('video')).filter(Boolean);
  const io = new IntersectionObserver(es => es.forEach(e => {
    const v = e.target; if (v.dataset.nvUser === 'pause') return;
    if (e.isIntersecting && !ruhig()) { v.preload = 'auto'; v.play().catch(() => {}); } else v.pause();
  }), { threshold: .35 });
  vids.forEach(v => io.observe(v));
  phones.forEach(p => {
    const v = p.querySelector('video'), b = p.querySelector('.nv-phone__pause'); if (!v || !b) return;
    const zeig = () => { const lauf = !v.paused; b.setAttribute('aria-label', lauf ? 'Video anhalten' : 'Video abspielen');
      b.innerHTML = lauf ? '<svg viewBox="0 0 14 14" aria-hidden="true" fill="currentColor"><rect x="2" y="1" width="3.5" height="12" rx="1"/><rect x="8.5" y="1" width="3.5" height="12" rx="1"/></svg>'
        : '<svg viewBox="0 0 14 14" aria-hidden="true" fill="currentColor"><path d="M3 1.5v11l9.5-5.5z"/></svg>'; };
    v.addEventListener('play', zeig); v.addEventListener('pause', zeig); zeig();
    b.addEventListener('click', () => { if (v.paused) { v.dataset.nvUser = ''; v.play().catch(() => {}); } else { v.dataset.nvUser = 'pause'; v.pause(); } });
  });
  D.addEventListener('nv:a11y', () => { if (ruhig()) vids.forEach(v => v.pause()); });
  const breit = matchMedia('(min-width: 768px)');
  const tick = () => {
    if (!breit.matches) return;
    const r = st.getBoundingClientRect(), p = clamp(1 - (r.top + r.height * .5 - innerHeight * .5) / (innerHeight * .9), 0, 1);
    const k = ruhig() ? 1 : p;
    phones.forEach((ph, i) => { if (i === 1) return; const s = i === 0 ? 1 : -1;
      ph.style.setProperty('--ry', `${s * 18 * (1 - k)}deg`); ph.style.setProperty('--rz', `${-s * 4 * (1 - k)}deg`); ph.style.setProperty('--ty', `${40 * (1 - k)}px`); });
  };
  addEventListener('scroll', () => raf(tick), { passive: true }); tick();
}

/* ---------------------------------------------------------------- Anlässe: das Foto folgt dem Zeiger */
function anlaesse() {
  const f = D.querySelector('.nv-follow'); const liste = D.querySelector('.nv-uses'); if (!f || !liste || !fein.matches) return;
  liste.querySelectorAll('.nv-use__thumb img').forEach(t => { const b = D.createElement('img'); b.src = t.currentSrc || t.src; b.alt = ''; b.decoding = 'async'; f.append(b); });
  const bilder = [...f.querySelectorAll('img')]; let x = 0, y = 0, cx = 0, cy = 0, laeuft = false;
  const loop = () => { cx += (x - cx) * .14; cy += (y - cy) * .14; f.style.transform = `translate3d(${cx - 150}px, ${cy - 190}px, 0) rotate(${(x - cx) * .04}deg)`;
    if (laeuft) raf(loop); };
  liste.querySelectorAll('.nv-use').forEach((a, i) => {
    a.addEventListener('pointerenter', () => { if (ruhig()) return; f.classList.add('is-on'); bilder.forEach((b, k) => b.classList.toggle('is-on', k === i)); if (!laeuft) { laeuft = true; raf(loop); } });
    a.addEventListener('pointerleave', () => { f.classList.remove('is-on'); laeuft = false; });
  });
  liste.addEventListener('pointermove', e => { x = e.clientX; y = e.clientY; }, { passive: true });
}

/* ---------------------------------------------------------------- Galerie: horizontal, angeheftet */
function galerie() {
  const g = D.querySelector('.nv-gallery'); if (!g) return;
  const track = g.querySelector('.nv-gallery__track'), bar = g.querySelector('.nv-gallery__bar');
  const shots = [...g.querySelectorAll('.nv-shot')];
  let weg = 0, statisch = true;
  const setup = () => {
    statisch = innerWidth < 900 || ruhig();
    g.classList.toggle('is-static', statisch);
    if (statisch) { g.style.height = ''; track.style.transform = ''; shots.forEach(s => s.querySelector('img')?.style.removeProperty('--px')); return; }
    weg = Math.max(0, track.scrollWidth - innerWidth + Math.max(24, (innerWidth - 1240) / 2));
    g.style.height = `${weg + innerHeight}px`; tick();
  };
  const tick = () => {
    if (statisch) return;
    const r = g.getBoundingClientRect(), p = clamp(-r.top / Math.max(1, g.offsetHeight - innerHeight), 0, 1);
    track.style.transform = `translate3d(${-p * weg}px, 0, 0)`;
    bar?.style.setProperty('--p', p);
    shots.forEach(s => { const b = s.getBoundingClientRect(); const m = (b.left + b.width / 2 - innerWidth / 2) / innerWidth;
      s.querySelector('img')?.style.setProperty('--px', `${m * -60}px`); });
  };
  addEventListener('scroll', () => raf(tick), { passive: true });
  addEventListener('resize', setup); D.addEventListener('nv:a11y', setup);
  addEventListener('load', setup); setup();
}

/* ---------------------------------------------------------------- Ablauf: Linie füllt sich */
function ablauf() {
  const s = D.querySelector('.nv-steps'); if (!s) return;
  const line = s.querySelector('.nv-steps__line'), steps = [...s.querySelectorAll('.nv-step')];
  const tick = () => {
    const r = s.getBoundingClientRect(), p = ruhig() ? 1 : clamp((innerHeight * .75 - r.top) / (r.height + innerHeight * .25), 0, 1);
    line?.style.setProperty('--p', p);
    steps.forEach((st, i) => st.classList.toggle('is-lit', p >= (i + .3) / steps.length));
  };
  addEventListener('scroll', () => raf(tick), { passive: true }); D.addEventListener('nv:a11y', tick); tick();
}

/* ---------------------------------------------------------------- Satz, der sich füllt */
function satz() {
  D.querySelectorAll('.nv-statement').forEach(el => {
    const worte = [];
    const walk = (n, hl) => [...n.childNodes].forEach(c => {
      if (c.nodeType === 3) {
        const frag = D.createDocumentFragment();
        c.textContent.split(/(\s+)/).forEach(t => { if (!t) return; if (/^\s+$/.test(t)) { frag.append(t); return; }
          const s = D.createElement('span'); s.className = 'nv-w' + (hl ? ' nv-w--hl' : ''); s.textContent = t; worte.push(s); frag.append(s); });
        c.replaceWith(frag);
      } else if (c.nodeType === 1) walk(c, hl || c.tagName === 'EM');
    });
    el.setAttribute('aria-label', el.textContent.replace(/\s+/g, ' ').trim());
    walk(el, false);
    [...el.children].forEach(c => c.setAttribute('aria-hidden', 'true'));
    const tick = () => { const r = el.getBoundingClientRect(), p = ruhig() ? 1 : clamp((innerHeight * .82 - r.top) / (r.height + innerHeight * .35), 0, 1);
      const n = Math.round(p * worte.length); worte.forEach((w, i) => w.classList.toggle('is-lit', i < n)); };
    addEventListener('scroll', () => raf(tick), { passive: true }); D.addEventListener('nv:a11y', tick); tick();
  });
}

/* ---------------------------------------------------------------- Karten: Licht folgt dem Zeiger, leichte Neigung */
function karten() {
  if (!fein.matches) return;
  D.querySelectorAll('.nv-price, .nv-case').forEach(k => {
    k.addEventListener('pointermove', e => {
      const r = k.getBoundingClientRect(), x = e.clientX - r.left, y = e.clientY - r.top;
      k.style.setProperty('--mx', `${x}px`); k.style.setProperty('--my', `${y}px`);
      if (k.matches('.nv-case') && !ruhig()) { k.style.setProperty('--ry', `${(x / r.width - .5) * 8}deg`); k.style.setProperty('--rx', `${(.5 - y / r.height) * 8}deg`); }
    });
    k.addEventListener('pointerleave', () => { k.style.setProperty('--rx', '0deg'); k.style.setProperty('--ry', '0deg'); });
  });
}

/* ---------------------------------------------------------------- Start */
function los() {
  clearTimeout(window.__nvSafe);
  anwenden(lies()); panel(); kopf(); hero(); einblenden(); zaehler(); showreel(); anlaesse(); galerie(); ablauf(); satz(); karten();
}
if (D.readyState === 'loading') D.addEventListener('DOMContentLoaded', los); else los();
