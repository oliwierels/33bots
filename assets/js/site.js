/* Robonova: Menü, Erscheinen, Videos im Sichtfeld, Anfrageformular, mobile Leiste. Keine externen Skripte, keine Cookies. */
(() => {
  'use strict';
  const doc = document.documentElement;
  const ruhig = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const kopf = document.querySelector('[data-kopf]');
  const menue = document.querySelector('[data-menue]');

  /* Kopf: Hintergrund nach dem Scrollen, Menü auf dem Handy */
  const scroll = () => kopf && kopf.classList.toggle('ist-gescrollt', scrollY > 24);
  addEventListener('scroll', scroll, { passive: true }); scroll();
  if (menue) {
    menue.addEventListener('click', () => {
      const offen = menue.getAttribute('aria-expanded') !== 'true';
      menue.setAttribute('aria-expanded', String(offen));
      kopf.classList.toggle('ist-offen', offen);
      document.body.style.overflow = offen ? 'hidden' : '';
    });
    document.querySelectorAll('.hauptnav a').forEach((a) => a.addEventListener('click', () => {
      if (kopf.classList.contains('ist-offen')) menue.click();
    }));
  }
  document.querySelectorAll('[data-untermenue]').forEach((b) => b.addEventListener('click', () => {
    const li = b.parentElement, offen = !li.classList.contains('ist-offen');
    li.classList.toggle('ist-offen', offen); b.setAttribute('aria-expanded', String(offen));
  }));

  /* Abschnitte erscheinen beim Scrollen */
  const anim = document.querySelectorAll('[data-anim]');
  if ('IntersectionObserver' in window && !ruhig) {
    const io = new IntersectionObserver((e) => e.forEach((x) => {
      if (x.isIntersecting) { x.target.classList.add('ist-da'); io.unobserve(x.target); }
    }), { rootMargin: '0px 0px -8% 0px', threshold: 0.08 });
    anim.forEach((el) => io.observe(el));
  } else {
    anim.forEach((el) => el.classList.add('ist-da'));
  }

  /* Videos: laden und laufen nur, solange sie zu sehen sind */
  const vids = document.querySelectorAll('video[data-auto]');
  if (!ruhig && 'IntersectionObserver' in window) {
    const vio = new IntersectionObserver((e) => e.forEach((x) => {
      const v = x.target;
      if (x.isIntersecting) {
        if (v.preload === 'none') { v.preload = 'auto'; v.load(); }
        const p = v.play(); if (p && p.catch) p.catch(() => {});
      } else if (!v.paused) v.pause();
    }), { threshold: 0.25 });
    vids.forEach((v) => vio.observe(v));
  } else {
    vids.forEach((v) => { v.removeAttribute('loop'); v.setAttribute('controls', ''); });
  }

  /* Mobile Leiste: erscheint nach dem ersten Bildschirm, verschwindet am Formular */
  const leiste = document.querySelector('[data-leiste]');
  const anfrage = document.getElementById('anfrage');
  if (leiste) {
    let amFormular = false;
    if (anfrage && 'IntersectionObserver' in window) {
      new IntersectionObserver((e) => { amFormular = e[0].isIntersecting; zeige(); }, { threshold: 0.05 }).observe(anfrage);
    }
    const zeige = () => leiste.classList.toggle('ist-sichtbar', scrollY > innerHeight * 0.8 && !amFormular);
    addEventListener('scroll', zeige, { passive: true }); zeige();
  }

  /* Anfrageformular: senden ohne Seitenwechsel, verständliche Fehler */
  document.querySelectorAll('[data-formular]').forEach((f) => {
    const status = f.querySelector('.formular__status');
    const knopf = f.querySelector('button[type="submit"]');
    f.addEventListener('submit', async (ev) => {
      ev.preventDefault();
      let fehler = null;
      f.querySelectorAll('[required]').forEach((el) => {
        const ok = el.type === 'email' ? /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(el.value.trim()) : el.value.trim() !== '';
        el.setAttribute('aria-invalid', String(!ok));
        if (!ok && !fehler) fehler = el;
      });
      if (fehler) {
        status.className = 'formular__status fehler';
        status.textContent = fehler.type === 'email' ? 'Bitte geben Sie eine gültige E-Mail-Adresse an.' : 'Bitte geben Sie Ihren Namen an.';
        fehler.focus();
        return;
      }
      knopf.disabled = true; const alt = knopf.textContent; knopf.textContent = 'Wird gesendet …';
      try {
        const r = await fetch(f.action, { method: 'POST', body: new FormData(f), headers: { Accept: 'application/json' } });
        if (!r.ok) throw new Error(String(r.status));
        f.reset();
        status.className = 'formular__status ok';
        status.textContent = 'Danke! Ihre Anfrage ist bei uns. Wir melden uns meist innerhalb von 30 Minuten.';
        if (window.dataLayer) window.dataLayer.push({ event: 'anfrage_gesendet' });
      } catch (e) {
        status.className = 'formular__status fehler';
        const mail = (document.querySelector('.anfrage__mail a') || {}).textContent || '';
        status.textContent = 'Das hat leider nicht geklappt. Schreiben Sie uns bitte direkt an ' + mail + '.';
      } finally {
        knopf.disabled = false; knopf.textContent = alt;
      }
    });
  });

  doc.classList.remove('ohne-js');
})();
