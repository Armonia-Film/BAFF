/* «Leggi tutto» sul telefono: nessun blocco di testo oltre circa 60 parole visibile di seguito.
   Il testo resta tutto nella pagina (anche per i motori di ricerca e senza JavaScript):
   sul telefono il seguito si apre con un pulsante. */
(function () {
  'use strict';
  if (!window.matchMedia || !window.matchMedia('(max-width: 767px)').matches) return;
  var main = document.querySelector('main');
  if (!main) return;
  var en = (document.documentElement.lang || '').indexOf('en') === 0;
  var APRI = en ? 'Read more' : 'Leggi tutto', CHIUDI = en ? 'Show less' : 'Riduci';
  var LIMITE = 60, TOLLERANZA = 15;
  var ESCLUSI = 'nav, form, table, figcaption, blockquote, summary, .apertura, .citazione, .rs, .piede, .testata, ' +
                '.menu, .cookie-banner, .search-overlay, .nota-arrivo, .albo, .numeri, .barre, .filtri, .gallery-item';
  function parole(el) { return (el.textContent.trim().match(/\S+/g) || []).length; }
  function pulsante(dopo, chiudi, mostra) {
    var b = document.createElement('button');
    b.type = 'button'; b.className = 'leggi-tutto'; b.textContent = APRI; b.setAttribute('aria-expanded', 'false');
    b.addEventListener('click', function () {
      var aperto = b.getAttribute('aria-expanded') === 'true';
      chiudi.forEach(function (e) { e.classList.toggle('testo-chiuso', aperto); });
      mostra.forEach(function (e) { e.classList.toggle('testo-nascosto', aperto); });
      b.setAttribute('aria-expanded', aperto ? 'false' : 'true');
      b.textContent = aperto ? APRI : CHIUDI;
    });
    dopo.insertAdjacentElement('afterend', b);
  }
  // 1. sequenze di paragrafi ed elenchi consecutivi
  var visti = [];
  main.querySelectorAll('p').forEach(function (p) {
    if (visti.indexOf(p) >= 0 || p.closest(ESCLUSI)) return;
    var serie = [], n = p;
    while (n && (n.tagName === 'P' || (/^(UL|OL)$/.test(n.tagName) && !n.className)) && !n.closest(ESCLUSI) && !n.querySelector('a.pulsante, .pulsante, input, button')) {
      serie.push(n); visti.push(n); n = n.nextElementSibling;
    }
    var tot = serie.reduce(function (a, e) { return a + parole(e); }, 0);
    if (tot <= LIMITE + TOLLERANZA) return;
    var conta = 0, i = 0;
    while (i < serie.length && conta + parole(serie[i]) <= LIMITE) { conta += parole(serie[i]); i++; }
    var chiudi = [], nascondi = serie.slice(Math.max(i, 1));
    if (i === 0) chiudi = [serie[0]];                    // il primo paragrafo da solo è già lungo: 4 righe
    chiudi.forEach(function (e) { e.classList.add('testo-chiuso'); });
    nascondi.forEach(function (e) { e.classList.add('testo-nascosto'); });
    pulsante(serie[serie.length - 1], chiudi, nascondi);
  });
  // 2. blocchi di testo senza paragrafi (descrizioni nelle schede vecchie)
  main.querySelectorAll('div, li, span').forEach(function (d) {
    if (d.closest(ESCLUSI) || d.classList.contains('testo-chiuso')) return;
    if (d.querySelector('p, div, ul, ol, h2, h3, h4, li, img, button')) return;
    if (d.tagName === 'SPAN' && getComputedStyle(d).display === 'inline') return;
    if (d.tagName === 'LI' && d.parentElement && d.parentElement.classList.contains('testo-nascosto')) return;
    if (parole(d) <= LIMITE + TOLLERANZA) return;
    d.classList.add('testo-chiuso');
    pulsante(d, [d], []);
  });
  // 3. estratti della rassegna: 3 righe, il resto con un tocco
  main.querySelectorAll('.rs__estratto').forEach(function (e) {
    var nascosto = e.clientHeight === 0;
    if (nascosto ? parole(e) <= 35 : e.scrollHeight <= e.clientHeight + 2) return;
    var b = document.createElement('button');
    b.type = 'button'; b.className = 'leggi-tutto leggi-tutto--piccolo'; b.textContent = APRI; b.setAttribute('aria-expanded', 'false');
    b.addEventListener('click', function () {
      var aperto = e.classList.toggle('rs__estratto--aperto');
      b.setAttribute('aria-expanded', aperto ? 'true' : 'false'); b.textContent = aperto ? CHIUDI : APRI;
    });
    e.insertAdjacentElement('afterend', b);
  });
})();
