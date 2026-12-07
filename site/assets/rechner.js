// NovaRobots Preisrechner. Dieselbe Formel wie der Kalkulator von robonova.pl, in Euro und mit der Anfahrt ab der
// deutsch-polnischen Grenze. Läuft im Browser und in Node (require), damit build.py die Beispiele auf der Seite
// gegen genau diese Rechnung prüfen kann.
(function (root) {
  // o: { tag, minimum, anteil {2,4,8}, rabatt, stunden, tage, km (null = Stadt unbekannt), satzKm, uebernachtung, schwelle, limit }
  function preis(o) {
    var proTag = o.tag * o.anteil[o.stunden];
    if (proTag < o.minimum) proTag = o.minimum;            // kürzester Auftritt: der Mindestpreis
    proTag = Math.ceil(proTag / 100) * 100;                // volle Hunderter
    var auftritt = proTag * o.tage;
    var rabatt = o.tage >= 2 ? Math.round(auftritt * o.rabatt) : 0; // ab dem zweiten Tag 15 % auf den Auftritt
    var anfahrt = 0, nacht = 0;
    if (o.km != null) {
      var strecke = o.km * 2 * o.satzKm;                   // hin und zurück ab der Grenze
      if (o.km > o.schwelle) { anfahrt = strecke; nacht = o.uebernachtung * o.tage; } // eine Fahrt, Übernachtungen
      else anfahrt = strecke * o.tage;                     // tägliche Fahrt
    }
    var reise = anfahrt + nacht, vorher = auftritt - rabatt + reise;
    if (reise > o.limit * vorher) reise = Math.round(reise / o.limit) - (auftritt - rabatt); // wie robonova: Obergrenze
    reise = reise > 0 ? Math.ceil(reise / 10) * 10 : 0;
    var summe = Math.ceil((auftritt - rabatt + reise) / 10) * 10;
    return { proTag: proTag, auftritt: auftritt, rabatt: rabatt, reise: reise, summe: summe };
  }
  if (typeof module !== 'undefined' && module.exports) module.exports = { preis: preis };
  if (typeof document === 'undefined') return;

  var daten = document.getElementById('rechner-daten');
  if (!daten) return;
  var D = JSON.parse(daten.textContent);
  var $ = function (id) { return document.getElementById(id); };
  var eur = function (n) { return String(Math.round(n)).replace(/\B(?=(\d{3})+(?!\d))/g, '.') + ' €'; };
  var tage = $('r-tage'), dauer = $('r-dauer'), stadt = $('r-stadt'), summe = $('r-summe'), zeilen = $('r-zeilen'), hinweis = $('r-hinweis'), knopf = $('r-uebernehmen');
  var text = '';
  function zeile(name, wert) {
    var li = document.createElement('li'), a = document.createElement('span'), b = document.createElement('span');
    a.className = 'rows__name'; b.className = 'rows__value'; a.textContent = name; b.textContent = wert; li.append(a, b); return li;
  }
  function rechne() {
    var n = +tage.value, h = +dauer.value, s = stadt.value, bekannt = s !== '' && s !== 'andere';
    var r = preis({ tag: D.tag, minimum: D.minimum, anteil: D.anteil, rabatt: D.rabatt, stunden: h, tage: n, km: bekannt ? +s : null,
                    satzKm: D.satzKm, uebernachtung: D.uebernachtung, schwelle: D.schwelle, limit: D.limit });
    var z = [zeile('Auftritt, ' + h + ' Stunden' + (n > 1 ? ' × ' + n + ' Tage' : ''), eur(r.auftritt))];
    if (r.rabatt) z.push(zeile('15 % ab dem zweiten Tag', '−' + eur(r.rabatt)));
    if (bekannt) z.push(zeile('Anfahrt ab der Grenze, ' + s + ' km', eur(r.reise)));
    zeilen.replaceChildren.apply(zeilen, z);
    summe.textContent = 'ab ' + eur(r.summe);
    hinweis.textContent = s === '' ? 'Wählen Sie eine Stadt, damit die Anfahrt dazukommt.' : s === 'andere' ? 'Für diese Stadt berechnen wir die Anfahrt im Angebot. Der Betrag enthält sie noch nicht.' : '';
    var name = stadt.options[stadt.selectedIndex].text;
    text = 'Richtpreis aus dem Preisrechner: ' + n + (n === 1 ? ' Tag' : ' Tage') + ', ' + h + ' Stunden pro Tag, ' + (bekannt ? name : 'Stadt noch offen') + ', ab ' + eur(r.summe) + ' netto.';
  }
  [tage, dauer, stadt].forEach(function (el) { el.addEventListener('change', rechne); });
  var schnell = document.querySelectorAll('[data-stadt]');
  function markiere() {
    var name = stadt.options[stadt.selectedIndex].text;
    schnell.forEach(function (b) { b.setAttribute('aria-pressed', String(b.getAttribute('data-stadt') === name)); });
  }
  schnell.forEach(function (b) {
    b.addEventListener('click', function () {
      for (var i = 0; i < stadt.options.length; i++) if (stadt.options[i].text === b.getAttribute('data-stadt')) stadt.selectedIndex = i;
      rechne(); markiere();
    });
  });
  stadt.addEventListener('change', markiere);
  rechne();
  knopf.addEventListener('click', function () {
    var f = $('f-nachricht'), o = $('f-ort');
    if (f && f.value.indexOf('Richtpreis aus dem Preisrechner') === -1) f.value = (f.value ? f.value + '\n\n' : '') + text;
    var s = stadt.value; if (o && !o.value && s !== '' && s !== 'andere') o.value = stadt.options[stadt.selectedIndex].text;
  });
})(typeof window !== 'undefined' ? window : this);
