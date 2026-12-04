/* ============================================
   B.A. Film Festival — Main JavaScript
   ============================================ */

document.addEventListener('DOMContentLoaded', () => {

    // --- Header scroll effect ---
    const header = document.getElementById('header');
    let lastScroll = 0;

    window.addEventListener('scroll', () => {
        const currentScroll = window.scrollY;
        if (currentScroll > 100) {
            header.classList.add('scrolled');
        } else {
            header.classList.remove('scrolled');
        }
        lastScroll = currentScroll;
    });

    // --- Menu (6 voci, uguale su telefono e computer) ---
    const burgerBtn = document.getElementById('burgerBtn');
    const menu = document.getElementById('menu');
    if (burgerBtn && menu) {
        const testo = burgerBtn.querySelector('.testata__menu-testo');
        const apri = (si) => {
            document.body.classList.toggle('menu-aperto', si);
            burgerBtn.setAttribute('aria-expanded', si ? 'true' : 'false');
            if (testo) testo.textContent = si ? burgerBtn.dataset.chiudi : burgerBtn.dataset.apri;
        };
        burgerBtn.addEventListener('click', () => apri(!document.body.classList.contains('menu-aperto')));
        document.addEventListener('keydown', (e) => {
            if (e.key === 'Escape') {
                if (document.body.classList.contains('menu-aperto')) { apri(false); burgerBtn.focus(); }
                menu.querySelectorAll('.menu__apri[aria-expanded="true"]').forEach(b => b.setAttribute('aria-expanded', 'false'));
            }
        });
        window.matchMedia('(min-width: 1024px)').addEventListener('change', () => apri(false));
        menu.querySelectorAll('.menu__apri').forEach(btn => {
            btn.addEventListener('click', () => {
                const aperto = btn.getAttribute('aria-expanded') === 'true';
                if (window.matchMedia('(min-width: 1024px)').matches) {
                    menu.querySelectorAll('.menu__apri').forEach(b => b.setAttribute('aria-expanded', 'false'));
                }
                btn.setAttribute('aria-expanded', aperto ? 'false' : 'true');
            });
        });
        document.addEventListener('click', (e) => {
            if (window.matchMedia('(min-width: 1024px)').matches && !menu.contains(e.target)) {
                menu.querySelectorAll('.menu__apri').forEach(b => b.setAttribute('aria-expanded', 'false'));
            }
        });
    }

    // --- Countdown timer ---
    const festivalDate = new Date('2026-03-21T09:00:00').getTime();
    let countdownInterval = null;

    function updateCountdown() {
        const now = new Date().getTime();
        const distance = festivalDate - now;

        const inlineEl = document.getElementById('countdownInline');

        if (distance > 0) {
            const days = Math.floor(distance / (1000 * 60 * 60 * 24));
            const hours = Math.floor((distance % (1000 * 60 * 60 * 24)) / (1000 * 60 * 60));
            const minutes = Math.floor((distance % (1000 * 60 * 60)) / (1000 * 60));
            const seconds = Math.floor((distance % (1000 * 60)) / 1000);

            if (inlineEl) inlineEl.textContent = String(days).padStart(2, '0') + ':' + String(hours).padStart(2, '0') + ':' + String(minutes).padStart(2, '0') + ':' + String(seconds).padStart(2, '0');
        } else {
            if (inlineEl) inlineEl.textContent = '00:00:00:00';
            if (countdownInterval) clearInterval(countdownInterval);
        }
    }

    if (document.getElementById('countdownInline')) {
        updateCountdown();
        countdownInterval = setInterval(updateCountdown, 1000);
    }

    // --- Editions Slider ---
    const track = document.getElementById('editionsTrack');
    const prevBtn = document.getElementById('sliderPrev');
    const nextBtn = document.getElementById('sliderNext');

    if (track && prevBtn && nextBtn) {
        let currentSlide = 0;
        const slides = track.querySelectorAll('.editions__slide');
        const totalSlides = slides.length;

        function getVisibleSlides() {
            const width = window.innerWidth;
            if (width <= 768) return 1;
            if (width <= 1024) return 2;
            return 3;
        }

        function updateSlider() {
            const visibleSlides = getVisibleSlides();
            const maxSlide = Math.max(0, totalSlides - visibleSlides);
            currentSlide = Math.min(currentSlide, maxSlide);

            const slideWidth = slides[0].offsetWidth;
            const gap = 24; // 1.5rem
            const offset = currentSlide * (slideWidth + gap);
            track.style.transform = `translateX(-${offset}px)`;

            prevBtn.style.opacity = currentSlide === 0 ? '0.3' : '1';
            nextBtn.style.opacity = currentSlide >= maxSlide ? '0.3' : '1';
        }

        prevBtn.addEventListener('click', () => {
            if (currentSlide > 0) {
                currentSlide--;
                updateSlider();
            }
        });

        nextBtn.addEventListener('click', () => {
            const visibleSlides = getVisibleSlides();
            const maxSlide = Math.max(0, totalSlides - visibleSlides);
            if (currentSlide < maxSlide) {
                currentSlide++;
                updateSlider();
            }
        });

        // Touch/drag support for slider
        let isDragging = false;
        let startX = 0;

        track.addEventListener('mousedown', (e) => {
            isDragging = true;
            startX = e.pageX;
        });

        track.addEventListener('mousemove', (e) => {
            if (!isDragging) return;
            e.preventDefault();
            const diff = e.pageX - startX;
            if (Math.abs(diff) > 60) {
                if (diff > 0 && currentSlide > 0) {
                    currentSlide--;
                    updateSlider();
                } else if (diff < 0) {
                    const visibleSlides = getVisibleSlides();
                    const maxSlide = Math.max(0, totalSlides - visibleSlides);
                    if (currentSlide < maxSlide) {
                        currentSlide++;
                        updateSlider();
                    }
                }
                isDragging = false;
            }
        });

        track.addEventListener('mouseup', () => { isDragging = false; });
        track.addEventListener('mouseleave', () => { isDragging = false; });

        // Touch events
        track.addEventListener('touchstart', (e) => {
            isDragging = true;
            startX = e.touches[0].pageX;
        }, { passive: true });

        track.addEventListener('touchmove', (e) => {
            if (!isDragging) return;
            const diff = e.touches[0].pageX - startX;
            if (Math.abs(diff) > 60) {
                if (diff > 0 && currentSlide > 0) {
                    currentSlide--;
                    updateSlider();
                } else if (diff < 0) {
                    const visibleSlides = getVisibleSlides();
                    const maxSlide = Math.max(0, totalSlides - visibleSlides);
                    if (currentSlide < maxSlide) {
                        currentSlide++;
                        updateSlider();
                    }
                }
                isDragging = false;
            }
        }, { passive: true });

        track.addEventListener('touchend', () => { isDragging = false; });

        window.addEventListener('resize', updateSlider);
        updateSlider();
    }

    // --- FAQ Accordion ---
    const faqItems = document.querySelectorAll('.faq-item');

    faqItems.forEach(item => {
        const question = item.querySelector('.faq-item__question');
        if (question) {
            question.addEventListener('click', () => {
                const isActive = item.classList.contains('active');

                // Close all other items
                faqItems.forEach(other => {
                    if (other !== item) {
                        other.classList.remove('active');
                        const otherBtn = other.querySelector('.faq-item__question');
                        if (otherBtn) otherBtn.setAttribute('aria-expanded', 'false');
                    }
                });

                // Toggle current item
                item.classList.toggle('active');
                question.setAttribute('aria-expanded', !isActive);
            });
        }
    });

    // --- Program Schedule Tabs ---
    const tabButtons = document.querySelectorAll('.schedule__tab');
    const tabPanels = document.querySelectorAll('.schedule__day');

    if (tabButtons.length > 0 && tabPanels.length > 0) {
        tabButtons.forEach(btn => {
            btn.addEventListener('click', () => {
                const dayId = btn.getAttribute('data-day');

                tabButtons.forEach(b => b.classList.remove('schedule__tab--active'));
                btn.classList.add('schedule__tab--active');

                tabPanels.forEach(panel => {
                    panel.classList.remove('schedule__day--active');
                });

                const targetDay = document.getElementById(dayId);
                if (targetDay) targetDay.classList.add('schedule__day--active');
            });
        });
    }

    // --- i18n helper ---
    const isEnglish = document.documentElement.lang === 'en';

    // Moduli (newsletter, contatti, stampa, accreditamenti): js/forms.js

    // --- Video YouTube: si caricano solo al clic, dal dominio senza cookie ---
    document.querySelectorAll('.yt-facade').forEach(btn => {
        btn.addEventListener('click', () => {
            const f = document.createElement('iframe');
            f.className = 'yt-frame';
            f.src = 'https://www.youtube-nocookie.com/embed/' + encodeURIComponent(btn.dataset.yt) + '?autoplay=1&rel=0';
            f.title = btn.dataset.title || 'YouTube';
            f.allow = 'autoplay; encrypted-media; picture-in-picture; fullscreen';
            f.allowFullscreen = true;
            f.referrerPolicy = 'strict-origin-when-cross-origin';
            btn.replaceWith(f);
            f.focus();
        });
    });

    // --- Cookie Banner ---
    const cookieBanner = document.getElementById('cookieBanner');
    if (cookieBanner && !localStorage.getItem('baff_cookie_consent')) {
        setTimeout(() => {
            cookieBanner.classList.add('visible');
        }, 1500);

        const acceptBtn = document.getElementById('cookieAccept');
        const rejectBtn = document.getElementById('cookieReject');

        if (acceptBtn) {
            acceptBtn.addEventListener('click', () => {
                localStorage.setItem('baff_cookie_consent', 'accepted');
                cookieBanner.classList.remove('visible');
            });
        }

        if (rejectBtn) {
            rejectBtn.addEventListener('click', () => {
                localStorage.setItem('baff_cookie_consent', 'rejected');
                cookieBanner.classList.remove('visible');
            });
        }
    }

    // --- Back to Top button ---
    const backToTop = document.querySelector('.back-to-top');
    if (backToTop) {
        window.addEventListener('scroll', () => {
            if (window.scrollY > 600) {
                backToTop.classList.add('visible');
            } else {
                backToTop.classList.remove('visible');
            }
        });
        backToTop.addEventListener('click', () => {
            window.scrollTo({ top: 0, behavior: 'smooth' });
        });
    }

    // --- Scroll animations (Intersection Observer) ---
    const fadeElements = document.querySelectorAll('.featured__main, .featured__card, .program__card, .info__card, .countdown__container, .newsletter__container, .stats__item, .timeline__item, .guest-card, .ticket-card');

    fadeElements.forEach(el => el.classList.add('fade-in'));

    const observer = new IntersectionObserver((entries) => {
        entries.forEach(entry => {
            if (entry.isIntersecting) {
                entry.target.classList.add('visible');
                observer.unobserve(entry.target);
            }
        });
    }, {
        threshold: 0.1,
        rootMargin: '0px 0px -50px 0px'
    });

    // Sicurezza: dopo 2,5 s tutto visibile (stampa, anteprime, osservatore assente)
    setTimeout(() => fadeElements.forEach(el => el.classList.add('visible')), 2500);

    fadeElements.forEach((el, i) => {
        const delayClass = `fade-in-delay-${(i % 4) + 1}`;
        el.classList.add(delayClass);
        observer.observe(el);
    });

});

/* Festival subnav — highlight active link on scroll */
const festivalLinks = document.querySelectorAll('.festival-subnav__link');
if (festivalLinks.length) {
  const sections = Array.from(festivalLinks).map(l => { const h = l.getAttribute('href'); return h && h.charAt(0) === '#' ? document.querySelector(h) : null; });
  window.addEventListener('scroll', () => {
    let current = '';
    sections.forEach(s => { if (s && window.scrollY >= s.offsetTop - 200) current = '#' + s.id; });
    festivalLinks.forEach(l => l.classList.toggle('active', l.getAttribute('href') === current));
  });
}
