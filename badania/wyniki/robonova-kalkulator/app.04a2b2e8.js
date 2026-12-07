(() => {
  const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const still = matchMedia('(prefers-reduced-motion: reduce)').matches;

  // nagłówek i menu
  const top = $('.top'), burger = $('.burger');
    const closeMenu = () => { top.classList.remove('is-open'); burger.setAttribute('aria-expanded', 'false'); burger.textContent = 'Menu'; };
  burger.addEventListener('click', () => {
    if (top.classList.contains('is-open')) return closeMenu();
    top.classList.add('is-open'); burger.setAttribute('aria-expanded', 'true'); burger.textContent = 'Zamknij';
  });
  $('.nav').addEventListener('click', e => { if (e.target.closest('a')) closeMenu(); });
  addEventListener('keydown', e => { if (e.key === 'Escape') closeMenu(); });

  // wideo: start po załadowaniu strony (nie konkuruje z wyświetleniem treści), gra tylko na ekranie;
  // przycisk pauzy daje kontrolę osobom, które nie chcą ruchu
  const vids = $$('video[data-auto]');
  const startVideos = () => {
    if (still || !('IntersectionObserver' in window)) { vids.forEach(v => v.controls = true); return; }
    const io = new IntersectionObserver(es => es.forEach(e => { const v = e.target; if (e.isIntersecting && !v.dataset.off) v.play().catch(() => { v.controls = true; }); else v.pause(); }), { threshold: .5 });
    vids.forEach(v => { io.observe(v); v.addEventListener('click', () => { if (v.paused) { delete v.dataset.off; v.play(); } else { v.dataset.off = 1; v.pause(); } }); });
  };
  if (document.readyState === 'complete') startVideos(); else addEventListener('load', startVideos);
  $$('.vctl').forEach(btn => {
    const v = btn.closest('figure') && btn.closest('figure').querySelector('video'); if (!v) return;
    const sync = () => { btn.textContent = v.paused ? 'Odtwórz' : 'Pauza'; btn.setAttribute('aria-label', v.paused ? 'Odtwórz nagranie' : 'Zatrzymaj nagranie'); };
    btn.addEventListener('click', () => { if (v.paused) { delete v.dataset.off; v.play().catch(() => {}); } else { v.dataset.off = 1; v.pause(); } });
    v.addEventListener('play', sync); v.addEventListener('pause', sync); sync();
  });

  // plan dnia: zakładki
  $$('.tab').forEach(b => b.addEventListener('click', () => {
    $$('.tab').forEach(x => x.setAttribute('aria-pressed', x === b));
    $$('[data-panel]').forEach(p => p.hidden = p.dataset.panel !== b.dataset.day);
  }));

  // formularz
  const today = new Date().toISOString().slice(0, 10);
  $$('input[type=date]').forEach(el => el.min = today);
  const form = $('#zapytanie');
  if (form) form.addEventListener('submit', async e => {
    e.preventDefault();
    const st = $('#form-status'), btn = $('button[type=submit]', form), d = Object.fromEntries(new FormData(form));
    const mail = form.dataset.mail, tel = form.dataset.phone, ep = form.dataset.endpoint;
    if (d.www) return; // pułapka na boty
    const kontakt = (tel ? 'Zadzwoń: ' + tel + ' albo napisz' : 'Napisz') + ' na ' + mail + '.';
    if (!ep) {
      const body = ['Rodzaj wydarzenia: ' + (d.type || ''), 'Data: ' + (d.date || 'do ustalenia'), 'Miejsce: ' + (d.city || ''), 'Liczba gości: ' + (d.guests || ''), '',
        'Imię: ' + (d.name || ''), 'E-mail: ' + (d.email || ''), 'Telefon: ' + (d.phone || ''), '', d.message || ''].join('\n');
      location.href = 'mailto:' + mail + '?subject=' + encodeURIComponent('Wycena robota: ' + (d.type || 'wydarzenie') + ', ' + (d.date || 'data do ustalenia')) + '&body=' + encodeURIComponent(body);
      st.textContent = 'Otwieramy Twój program pocztowy z gotową wiadomością. ' + kontakt;
      return;
    }
    const payload = {
      name: (d.name || '').trim(), email: (d.email || '').trim(), phone: d.phone || '—',
      event_type: d.type || '—', date: d.date || 'do ustalenia', location: d.city || '—',
      guests: d.guests || '—', message: d.message || '—', zrodlo: 'robonova.pl',
      _subject: 'Robonova: zapytanie, ' + (d.type || 'wydarzenie') + ', ' + (d.date || 'termin do ustalenia')
    };
    btn.disabled = true; st.textContent = 'Wysyłamy…';
    try {
      const r = await fetch(ep, { method: 'POST', headers: { Accept: 'application/json', 'Content-Type': 'application/json' }, body: JSON.stringify(payload) });
      if (!r.ok) throw new Error('HTTP ' + r.status);
      const ok = document.createElement('div'); ok.setAttribute('role', 'status'); ok.style.display = 'grid'; ok.style.gap = '12px'; ok.style.gridColumn = '1 / -1';
      const h = document.createElement('p'); h.className = 'caps'; h.style.fontSize = 'clamp(2rem,4vw,3rem)'; h.textContent = 'Mamy Twoje zgłoszenie.';
      const p = document.createElement('p'); p.className = 'lead';
      p.append('Odezwiemy się na adres ', Object.assign(document.createElement('strong'), { textContent: payload.email }), '. ' + (tel ? 'Możesz też zadzwonić: ' + tel + '.' : ''));
      ok.append(h, p); form.replaceChildren(ok);
    } catch (err) {
      st.textContent = 'Nie udało się wysłać formularza. ' + kontakt;
      btn.disabled = false;
    }
  });
})();
