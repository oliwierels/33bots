// Kalkulator wyceny. Ten plik działa w przeglądarce (okno) i w Node (require), dzięki czemu
// te same wzory można testować poza stroną.
(function (root) {
  var GODZ = { 2: 0.5, 4: 0.75, 8: 1 }; // krótszy występ jako ułamek ceny za 8 godzin

  // o: { cena8h, godz (2|4|8), dni, noc (godziny po 22:00 jednego dnia), km (null = bez dojazdu),
  //      stawkaKm, nocleg, prog, limit }
  function wycena(o) {
    var bazaDzien = o.cena8h * GODZ[o.godz];
    var nocDzien = o.noc * (bazaDzien / o.godz) * 0.5; // godziny po 22:00 liczą się x1,5
    if (o.minimum && bazaDzien < o.minimum) bazaDzien = o.minimum; // małe pakiety: najniższa cena występu
    bazaDzien = Math.ceil(bazaDzien / 100) * 100;                    // pełne setki, żeby pozycje dawały równą sumę
    var wystep = Math.round(bazaDzien * o.dni), nocna = Math.round(nocDzien * o.dni);
    var dojazd = 0, nocleg = 0;
    if (o.km != null) {
      var trasa = o.km * 2 * o.stawkaKm;
      if (o.km > o.prog) { dojazd = trasa; nocleg = o.nocleg * o.dni; } // jeden przejazd i noclegi
      else dojazd = trasa * o.dni;                                        // codzienny powrót
    }
    dojazd = Math.round(dojazd);
    var sub = wystep + nocna + dojazd + nocleg, podwyzka = 0;
    if (dojazd + nocleg > o.limit * sub) { // dojazd z noclegiem nie może przekroczyć limitu ceny
      var t = Math.round((dojazd + nocleg) / o.limit); podwyzka = t - sub; sub = t;
    }
    // Zaokrąglamy dojazd w górę do 100 zł i końcową kwotę w górę do 100 zł, żeby pozycje dawały równą sumę.
    var dojazdRazem = dojazd + nocleg + podwyzka;
    var dojazdZ = dojazdRazem > 0 ? Math.ceil(dojazdRazem / 100) * 100 : 0;
    var przed = wystep + nocna + dojazdZ;
    var rabatPct = o.dni >= 3 ? 15 : o.dni === 2 ? 10 : 0;
    var razem = Math.ceil((przed - Math.round(przed * rabatPct / 100)) / 100) * 100;
    return { wystep: wystep, nocna: nocna, dojazd: dojazdZ, rabat: przed - razem, rabatPct: rabatPct, razem: razem, doOferty: razem };
  }

  if (typeof module !== 'undefined' && module.exports) module.exports = { wycena: wycena };
  if (typeof document === 'undefined') return;

  var kd = document.getElementById('kalk-data');
  if (!kd) return;
  var K = JSON.parse(kd.textContent);
  var $ = function (id) { return document.getElementById(id); };
  var zl = function (n) { return String(Math.round(n)).replace(/\B(?=(\d{3})+(?!\d))/g, ' ') + ' zł'; };
  var dni = $('kalk-dni'), miasto = $('kalk-miasto'), suma = $('kalk-suma'), rozb = $('kalk-rozbicie'), uwaga = $('kalk-uwaga'), cta = $('kalk-cta');
  var opis = '';
  var godz = function () { return +document.querySelector('input[name="kalk-godz"]:checked').value; };

  function licz() {
    var g = godz(), n = +dni.value;
    var m = miasto.value, znane = m !== '' && m !== 'inne';
    var r = wycena({ cena8h: K.cena8h, godz: g, dni: n, noc: 0, km: znane ? +m : null, stawkaKm: K.stawkaKm, nocleg: K.nocleg, prog: K.prog, limit: K.limit, minimum: K.minimum });
    var wiersze = [['Występ, ' + g + ' godz.' + (n > 1 ? ' × ' + n + ' dni' : ''), r.wystep]];
    if (znane) wiersze.push(['Dojazd i logistyka', r.dojazd]);
    if (r.rabat) wiersze.push(['Rabat za ' + n + ' dni', -r.rabat]);
    rozb.replaceChildren.apply(rozb, wiersze.map(function (w) {
      var li = document.createElement('li'), a = document.createElement('span'), b = document.createElement('span');
      a.textContent = w[0]; b.textContent = (w[1] < 0 ? '−' : '') + zl(Math.abs(w[1])); b.className = 'num'; li.append(a, b); return li;
    }));
    suma.textContent = 'od ' + zl(r.doOferty);
    uwaga.textContent = m === '' ? 'Wybierz miasto, żeby doliczyć dojazd.' : m === 'inne' ? 'Dla tego miasta dojazd wyceniamy indywidualnie. Kwota go nie obejmuje.' : '';
    var nazwa = miasto.options[miasto.selectedIndex].text;
    opis = 'Wstępna wycena z kalkulatora: ' + n + ' ' + (n === 1 ? 'dzień' : 'dni') + ', ' + g + ' godz.' + ', ' + (znane ? nazwa : 'miasto do ustalenia') + ', od ' + zl(r.doOferty) + ' netto.';
  }
  [dni, miasto].forEach(function (el) { el.addEventListener('change', licz); });
  Array.prototype.forEach.call(document.querySelectorAll('input[name="kalk-godz"]'), function (el) { el.addEventListener('change', licz); });
  licz();
  cta.addEventListener('click', function () { var f = $('f-msg'); if (f && f.value.indexOf('Wstępna wycena') === -1) f.value = (f.value ? f.value + '\n\n' : '') + opis; });
})(typeof window !== 'undefined' ? window : this);
