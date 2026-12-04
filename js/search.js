/* ============================================
   BAFF — ricerca nel sito.
   L'indice (js/indice-ricerca.js) lo scrive genera.py a ogni costruzione
   con il testo vero di tutte le pagine: non si modifica a mano.
   Si scarica solo alla prima apertura della ricerca.
   ============================================ */
(function () {
  'use strict';

  var en = document.documentElement.lang === 'en';
  var T = en
    ? { min: 'Type at least 2 characters…', none: 'No results for', load: 'Loading…' }
    : { min: 'Scrivi almeno 2 caratteri…', none: 'Nessun risultato per', load: 'Caricamento…' };

  function normalize(str) {
    return (str || '').toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '')
      .replace(/[^a-z0-9\s]/g, ' ').replace(/\s+/g, ' ').trim();
  }

  function escapeHtml(str) {
    return String(str).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  }

  function excerpt(body, terms) {
    var nb = normalize(body), pos = -1;
    terms.forEach(function (t) { var p = nb.indexOf(t); if (p !== -1 && (pos === -1 || p < pos)) pos = p; });
    if (pos === -1) pos = 0;
    var start = Math.max(0, pos - 50), end = Math.min(body.length, start + 140);
    var txt = escapeHtml(body.substring(start, end));
    terms.forEach(function (t) {
      if (t.length < 2) return;
      txt = txt.replace(new RegExp('(' + t.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + ')', 'gi'), '<strong>$1</strong>');
    });
    return (start > 0 ? '…' : '') + txt + (end < body.length ? '…' : '');
  }

  function search(index, query) {
    var terms = normalize(query).split(' ').filter(Boolean);
    var lang = en ? 'en' : 'it';
    var out = [];
    index.forEach(function (it) {
      if (!it._t) { it._t = normalize(it.t); it._b = normalize(it.b); }
      var score = 0, hit = 0;
      terms.forEach(function (t) {
        if (it._t.indexOf(t) !== -1) { score += 10; hit++; }
        else if (it._b.indexOf(t) !== -1) { hit++; }
        if (it._b.indexOf(t) !== -1) score += 1;
      });
      if (hit < terms.length) return;
      if (it.l === lang) score += 3;
      out.push({ it: it, score: score });
    });
    out.sort(function (a, b) { return b.score - a.score; });
    return out.slice(0, 12).map(function (r) { r.ex = excerpt(r.it.b, terms); return r; });
  }

  function init() {
    var overlay = document.getElementById('searchOverlay');
    var input = document.getElementById('searchInput');
    var results = document.getElementById('searchResults');
    if (!overlay || !input || !results) return;
    var base = results.getAttribute('data-base') || '';
    var opener = null;

    function load(cb) {
      if (window.BAFF_INDICE) return cb(window.BAFF_INDICE);
      var s = document.createElement('script');
      s.src = results.getAttribute('data-indice');
      s.onload = function () { cb(window.BAFF_INDICE || []); };
      document.head.appendChild(s);
    }

    function open(e) {
      if (e) e.preventDefault();
      opener = document.activeElement;
      overlay.classList.add('is-open');
      document.body.style.overflow = 'hidden';
      load(function () {});
      setTimeout(function () { input.focus(); }, 50);
    }

    function close() {
      overlay.classList.remove('is-open');
      document.body.style.overflow = '';
      input.value = '';
      if (opener && opener.focus) opener.focus();
    }

    Array.prototype.forEach.call(document.querySelectorAll('.search-trigger'), function (b) { b.addEventListener('click', open); });
    Array.prototype.forEach.call(document.querySelectorAll('#searchClose, #searchOverlayBackdrop'), function (b) { b.addEventListener('click', close); });
    document.addEventListener('keydown', function (e) { if (e.key === 'Escape' && overlay.classList.contains('is-open')) close(); });

    var timer;
    input.addEventListener('input', function () {
      clearTimeout(timer);
      timer = setTimeout(function () {
        var q = input.value.trim();
        if (q.length < 2) { results.innerHTML = '<p class="search-overlay__hint">' + T.min + '</p>'; return; }
        results.innerHTML = '<p class="search-overlay__hint">' + T.load + '</p>';
        load(function (index) {
          var found = search(index, q);
          if (!found.length) {
            results.innerHTML = '<p class="search-overlay__hint">' + T.none + ' «<strong>' + escapeHtml(q) + '</strong>»</p>';
            return;
          }
          results.innerHTML = '<ul class="search-overlay__list">' + found.map(function (r) {
            return '<li><a href="' + base + r.it.u + '" class="search-overlay__result"><span class="search-overlay__result-info">' +
              '<span class="search-overlay__result-title">' + escapeHtml(r.it.t) + '</span>' +
              '<span class="search-overlay__result-section">' + escapeHtml(r.it.s) + '</span>' +
              '<span class="search-overlay__result-excerpt">' + r.ex + '</span></span></a></li>';
          }).join('') + '</ul>';
        });
      }, 150);
    });
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
  else init();
})();
