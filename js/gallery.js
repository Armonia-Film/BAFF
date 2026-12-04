(function () {
    'use strict';

    // --- Filter buttons ---
    var filterBtns = document.querySelectorAll('.gallery-filters__btn');
    var items = document.querySelectorAll('.gallery-item');
    var years = document.querySelectorAll('.gallery-year');
    var sections = document.querySelectorAll('.gallery-section');
    var counter = document.getElementById('galleryCount');
    var lightbox = document.getElementById('lightbox');
    var lightboxImg = document.getElementById('lightboxImg');
    var lightboxCaption = document.getElementById('lightboxCaption');
    var lightboxClose = document.getElementById('lightboxClose');
    var lightboxPrev = document.getElementById('lightboxPrev');
    var lightboxNext = document.getElementById('lightboxNext');

    if (!filterBtns.length || !items.length) return;

    var visibleItems = [];
    var currentIndex = 0;

    function updateVisible() {
        visibleItems = [];
        items.forEach(function (item) {
            if (!item.classList.contains('gallery-item--hidden')) {
                visibleItems.push(item);
            }
        });
        if (counter) {
            counter.textContent = visibleItems.length + (visibleItems.length === 1 ? ' foto' : ' foto');
        }
    }

    function match(el, year) {
        return year === 'all' || el.getAttribute('data-year') === year;
    }

    function filterByYear(year) {
        items.forEach(function (item) {
            item.classList.toggle('gallery-item--hidden', !match(item, year));
        });
        years.forEach(function (el) {
            el.classList.toggle('gallery-year--hidden', !match(el, year));
        });
        sections.forEach(function (el) {
            el.classList.toggle('gallery-section--hidden', !match(el, year));
        });
        filterBtns.forEach(function (b) {
            var on = b.getAttribute('data-year') === year;
            b.classList.toggle('active', on);
            b.setAttribute('aria-pressed', on ? 'true' : 'false');
        });
        updateVisible();
    }

    filterBtns.forEach(function (btn) {
        btn.addEventListener('click', function () {
            var y = btn.getAttribute('data-year');
            filterByYear(y);
            if (history.replaceState) {
                history.replaceState(null, '', y === 'all' ? '#tutti' : '#anno-' + y);
            }
        });
    });

    // Init: anno dall'indirizzo (#anno-2019), altrimenti il pulsante attivo, altrimenti "Tutti"
    function yearFromHash() {
        var m = (location.hash || '').match(/^#anno-(\d{4})$/);
        if (m && document.querySelector('.gallery-filters__btn[data-year="' + m[1] + '"]')) return m[1];
        if (location.hash === '#tutti') return 'all';
        return null;
    }
    var start = yearFromHash();
    if (!start) {
        var act = document.querySelector('.gallery-filters__btn.active');
        start = act ? act.getAttribute('data-year') : 'all';
    }
    filterByYear(start);
    window.addEventListener('hashchange', function () {
        var y = yearFromHash();
        if (y) filterByYear(y);
    });

    // --- Lightbox ---
    function openLightbox(index) {
        if (index < 0 || index >= visibleItems.length) return;
        currentIndex = index;
        var item = visibleItems[index];
        var img = item.querySelector('img');
        lightboxImg.src = item.getAttribute('data-full') || img.src;
        lightboxImg.alt = img.alt;
        lightboxCaption.textContent = item.getAttribute('data-caption') || ('BAFF ' + item.getAttribute('data-year'));
        lightbox.classList.add('active');
        document.body.style.overflow = 'hidden';
    }

    function closeLightbox() {
        lightbox.classList.remove('active');
        document.body.style.overflow = '';
        lightboxImg.src = '';
    }

    function prevImage() {
        if (visibleItems.length === 0) return;
        currentIndex = (currentIndex - 1 + visibleItems.length) % visibleItems.length;
        openLightbox(currentIndex);
    }

    function nextImage() {
        if (visibleItems.length === 0) return;
        currentIndex = (currentIndex + 1) % visibleItems.length;
        openLightbox(currentIndex);
    }

    // Click / tastiera sulle foto
    items.forEach(function (item) {
        if (!item.hasAttribute('tabindex')) item.setAttribute('tabindex', '0');
        item.setAttribute('role', 'button');
        item.addEventListener('click', function () {
            var idx = visibleItems.indexOf(item);
            if (idx !== -1) openLightbox(idx);
        });
        item.addEventListener('keydown', function (e) {
            if (e.key === 'Enter' || e.key === ' ') {
                e.preventDefault();
                var idx = visibleItems.indexOf(item);
                if (idx !== -1) openLightbox(idx);
            }
        });
    });

    lightboxClose.addEventListener('click', closeLightbox);
    lightboxPrev.addEventListener('click', prevImage);
    lightboxNext.addEventListener('click', nextImage);

    // Click backdrop to close
    lightbox.addEventListener('click', function (e) {
        if (e.target === lightbox || e.target === document.querySelector('.lightbox__content')) {
            closeLightbox();
        }
    });

    // Keyboard navigation
    document.addEventListener('keydown', function (e) {
        if (!lightbox.classList.contains('active')) return;
        if (e.key === 'Escape') closeLightbox();
        if (e.key === 'ArrowLeft') prevImage();
        if (e.key === 'ArrowRight') nextImage();
    });
})();
