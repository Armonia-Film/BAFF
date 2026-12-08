/* Notizie: filtro per anno (nessuna dipendenza). */
(function () {
    var anno = document.getElementById('nzAnno');
    var sezioni = Array.prototype.slice.call(document.querySelectorAll('.rs-anno'));
    if (!anno || !sezioni.length) return;
    var en = document.documentElement.lang === 'en';
    var esito = document.getElementById('nzEsito');
    var vuoto = document.getElementById('nzVuoto');

    function applica() {
        var a = anno.value, tot = 0;
        sezioni.forEach(function (sec) {
            var ok = !a || sec.getAttribute('data-anno') === a;
            sec.hidden = !ok;
            if (ok) tot += sec.querySelectorAll('.nz').length;
        });
        esito.textContent = en ? (tot + (tot === 1 ? ' item' : ' items')) : (tot + (tot === 1 ? ' notizia' : ' notizie'));
        vuoto.hidden = tot !== 0;
        if (history.replaceState) history.replaceState(null, '', location.pathname + (a ? '?anno=' + a : '') + location.hash);
    }
    var p = new URLSearchParams(location.search);
    if (p.get('anno')) anno.value = p.get('anno');
    anno.addEventListener('change', applica);
    document.getElementById('nzAzzera').addEventListener('click', function () { anno.value = ''; applica(); });
    applica();
})();
