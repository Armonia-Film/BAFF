/* Visualizzatore delle foto nelle pagine d'archivio (edizioni e Archivio).
   Senza JavaScript il collegamento apre semplicemente l'immagine grande. */
(function () {
    'use strict';
    var links = Array.prototype.slice.call(document.querySelectorAll('a.archivio-zoom'));
    if (!links.length) return;

    var lb = document.createElement('div');
    lb.className = 'archivio-lb';
    lb.setAttribute('role', 'dialog');
    lb.setAttribute('aria-modal', 'true');
    lb.setAttribute('aria-label', 'Visualizzatore immagini');
    lb.innerHTML = '<button class="archivio-lb__close" aria-label="Chiudi">&times;</button>' +
        '<button class="archivio-lb__prev" aria-label="Precedente">&#10094;</button>' +
        '<button class="archivio-lb__next" aria-label="Successiva">&#10095;</button>' +
        '<img alt=""><p></p>';
    document.body.appendChild(lb);
    var img = lb.querySelector('img');
    var cap = lb.querySelector('p');
    var gruppo = [];
    var idx = 0;

    function mostra(i) {
        idx = (i + gruppo.length) % gruppo.length;
        var a = gruppo[idx];
        var t = a.querySelector('img');
        img.src = a.getAttribute('href');
        img.alt = t ? t.alt : '';
        cap.textContent = a.getAttribute('data-caption') || (t ? t.alt : '');
        var multi = gruppo.length > 1;
        lb.querySelector('.archivio-lb__prev').style.display = multi ? '' : 'none';
        lb.querySelector('.archivio-lb__next').style.display = multi ? '' : 'none';
    }

    function apri(a) {
        var box = a.closest('.archivio-foto, .page-section') || document.body;
        gruppo = Array.prototype.slice.call(box.querySelectorAll('a.archivio-zoom'));
        mostra(gruppo.indexOf(a));
        lb.classList.add('active');
        document.body.style.overflow = 'hidden';
    }

    function chiudi() {
        lb.classList.remove('active');
        document.body.style.overflow = '';
        img.src = '';
    }

    links.forEach(function (a) {
        a.addEventListener('click', function (e) {
            e.preventDefault();
            apri(a);
        });
    });
    lb.querySelector('.archivio-lb__close').addEventListener('click', chiudi);
    lb.querySelector('.archivio-lb__prev').addEventListener('click', function () { mostra(idx - 1); });
    lb.querySelector('.archivio-lb__next').addEventListener('click', function () { mostra(idx + 1); });
    lb.addEventListener('click', function (e) { if (e.target === lb) chiudi(); });
    document.addEventListener('keydown', function (e) {
        if (!lb.classList.contains('active')) return;
        if (e.key === 'Escape') chiudi();
        if (e.key === 'ArrowLeft') mostra(idx - 1);
        if (e.key === 'ArrowRight') mostra(idx + 1);
    });
})();
