/* Rassegna stampa: filtri per anno e per testata (nessuna dipendenza). */
(function () {
    var chips = Array.prototype.slice.call(document.querySelectorAll('.rassegna-chip'));
    var select = document.getElementById('rassegnaTestata');
    var years = Array.prototype.slice.call(document.querySelectorAll('.rassegna-year'));
    var result = document.getElementById('rassegnaResult');
    var vuoto = document.getElementById('rassegnaVuoto');
    if (!select || !years.length) return;
    var state = { year: '', testata: '' };

    function apply() {
        var tot = 0;
        years.forEach(function (sec) {
            var yearOk = !state.year || sec.getAttribute('data-year') === state.year;
            var shown = 0;
            Array.prototype.forEach.call(sec.querySelectorAll('.rassegna-item'), function (it) {
                var ok = yearOk && (!state.testata || it.getAttribute('data-testata') === state.testata);
                it.hidden = !ok;
                if (ok) shown++;
            });
            sec.hidden = shown === 0;
            tot += shown;
        });
        chips.forEach(function (c) {
            var on = c.getAttribute('data-year') === state.year;
            c.classList.toggle('is-active', on);
            c.setAttribute('aria-pressed', on ? 'true' : 'false');
        });
        result.textContent = tot + (tot === 1 ? ' voce' : ' voci') +
            (state.year ? ' nell’anno ' + state.year : ' in tutti gli anni') +
            (state.testata ? ', testata «' + state.testata + '»' : '');
        vuoto.hidden = tot !== 0;
    }

    chips.forEach(function (c) {
        c.addEventListener('click', function () {
            state.year = c.getAttribute('data-year');
            apply();
        });
    });
    Array.prototype.forEach.call(document.querySelectorAll('.rassegna-stat'), function (a) {
        a.addEventListener('click', function () {
            state.year = ''; state.testata = ''; select.value = ''; apply();
        });
    });
    select.addEventListener('change', function () { state.testata = select.value; apply(); });
    apply();
    if (location.hash) {
        var t = document.getElementById(location.hash.slice(1));
        if (t) setTimeout(function () { t.scrollIntoView(); }, 50);
    }
})();
