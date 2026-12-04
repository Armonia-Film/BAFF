/* Rassegna stampa: filtri per anno, testata e ricerca nel testo (nessuna dipendenza). */
(function () {
    var anno = document.getElementById('rsAnno');
    var testata = document.getElementById('rsTestata');
    var cerca = document.getElementById('rsCerca');
    var esito = document.getElementById('rsEsito');
    var vuoto = document.getElementById('rsVuoto');
    var sezioni = Array.prototype.slice.call(document.querySelectorAll('.rs-anno'));
    if (!anno || !sezioni.length) return;
    var en = document.documentElement.lang === 'en';

    function norm(s) {
        return (s || '').toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '');
    }

    function applica() {
        var a = anno.value, t = testata.value, q = norm(cerca.value.trim());
        var tot = 0;
        sezioni.forEach(function (sec) {
            var visibili = 0;
            var okAnno = !a || sec.getAttribute('data-anno') === a;
            Array.prototype.forEach.call(sec.querySelectorAll('.rs'), function (v) {
                var ok = okAnno && (!t || v.getAttribute('data-testata') === t) &&
                    (!q || norm(v.getAttribute('data-testo')).indexOf(q) !== -1);
                v.hidden = !ok;
                if (ok) visibili++;
            });
            sec.hidden = visibili === 0;
            tot += visibili;
        });
        esito.textContent = en ? (tot + (tot === 1 ? ' item' : ' items')) : (tot + (tot === 1 ? ' voce' : ' voci'));
        vuoto.hidden = tot !== 0;
        var qs = [];
        if (a) qs.push('anno=' + a);
        if (t) qs.push('testata=' + encodeURIComponent(t));
        if (q) qs.push('cerca=' + encodeURIComponent(cerca.value.trim()));
        if (history.replaceState) history.replaceState(null, '', location.pathname + (qs.length ? '?' + qs.join('&') : '') + location.hash);
    }

    var p = new URLSearchParams(location.search);
    if (p.get('anno')) anno.value = p.get('anno');
    if (p.get('testata')) testata.value = p.get('testata');
    if (p.get('cerca')) cerca.value = p.get('cerca');

    anno.addEventListener('change', applica);
    testata.addEventListener('change', applica);
    var attesa;
    cerca.addEventListener('input', function () { clearTimeout(attesa); attesa = setTimeout(applica, 150); });
    document.getElementById('rsAzzera').addEventListener('click', function () {
        anno.value = ''; testata.value = ''; cerca.value = ''; applica();
    });
    Array.prototype.forEach.call(document.querySelectorAll('[data-filtro-anno]'), function (l) {
        l.addEventListener('click', function () { anno.value = ''; testata.value = ''; cerca.value = ''; applica(); });
    });
    applica();
})();
