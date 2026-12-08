/* Albo d'oro: filtri per anno, categoria e testo (premi.html, en/premi.html) */
(function () {
  var f = document.getElementById('filtriPremi');
  if (!f) return;
  var anno = document.getElementById('prAnno'), cat = document.getElementById('prCat'),
      cerca = document.getElementById('prCerca'), azzera = document.getElementById('prAzzera'),
      esito = document.getElementById('prEsito'), vuoto = document.getElementById('prVuoto');
  var en = document.documentElement.lang === 'en';
  var sezioni = Array.prototype.slice.call(document.querySelectorAll('.premi-anno'));
  function norm(s) { return (s || '').toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, ''); }
  function applica() {
    var a = anno.value, c = cat.value, q = norm(cerca.value.trim()), n = 0;
    sezioni.forEach(function (s) {
      var vis = 0;
      if (a && s.getAttribute('data-anno') !== a) { s.hidden = true; return; }
      s.querySelectorAll('.premio').forEach(function (p) {
        var ok = (!c || p.getAttribute('data-categoria') === c) && (!q || norm(p.textContent).indexOf(q) !== -1);
        p.hidden = !ok; if (ok) vis++;
      });
      s.hidden = vis === 0; n += vis;
      var d = s.querySelector('details.premi__altri'); if (d && (c || q)) d.open = true;
    });
    var attivi = a || c || q;
    esito.textContent = attivi ? (en ? n + ' awards found' : n + ' premi trovati') : '';
    vuoto.hidden = n !== 0;
  }
  [anno, cat].forEach(function (el) { el.addEventListener('change', applica); });
  cerca.addEventListener('input', applica);
  azzera.addEventListener('click', function () { anno.value = ''; cat.value = ''; cerca.value = ''; applica(); });
  if (location.hash && /^#anno-\d{4}$/.test(location.hash)) { /* l'ancora porta già all'anno */ }
})();
