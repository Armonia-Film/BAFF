/**
 * BAFF — invio dei moduli tramite Web3Forms.
 * La chiave si imposta in js/config.js. Senza chiave il modulo non finge
 * l'invio: mostra l'indirizzo email e prepara un messaggio già compilato.
 */
(function () {
    'use strict';
    var cfg = window.BAFF_CONFIG || {};
    var key = (cfg.web3formsKey || '').trim();
    var email = cfg.emailContatto || 'info@bafilmfestival.it';
    var isEn = document.documentElement.lang === 'en';

    var T = isEn ? {
        off: 'The online form is not active yet. Please write to us at ',
        mail: 'Open a pre-filled email',
        sending: 'Sending…',
        fail: 'The message could not be sent. Please write to us at ',
        ok: 'Thank you, your message has been sent.'
    } : {
        off: 'Il modulo online non è ancora attivo. Per ora scrivici a ',
        mail: 'Apri un’email già compilata',
        sending: 'Invio in corso…',
        fail: 'Non è stato possibile inviare il messaggio. Scrivici a ',
        ok: 'Grazie, il messaggio è stato inviato.'
    };

    function forms() {
        return Array.prototype.slice.call(document.querySelectorAll('form[action*="web3forms"]'));
    }

    function fieldLabel(form, el) {
        if (el.id) {
            var l = form.querySelector('label[for="' + el.id + '"]');
            if (l) return l.textContent.replace(/\*/g, '').trim();
        }
        return el.getAttribute('aria-label') || el.placeholder || el.name;
    }

    function subjectOf(form) {
        var s = form.querySelector('[name="subject"]');
        var base = s ? s.value.replace(/ - .*$/, '') : 'BAFF';
        var extra = (form.getAttribute('data-subject-fields') || '').split(',')
            .map(function (n) { var e = form.querySelector('[name="' + n.trim() + '"]'); return e ? e.value.trim() : ''; })
            .filter(Boolean).join(' ');
        return extra ? base + ' - ' + extra : base;
    }

    function mailtoOf(form) {
        var lines = [];
        Array.prototype.forEach.call(form.elements, function (el) {
            if (!el.name || el.type === 'hidden' || el.type === 'submit' || el.type === 'button' || el.name === 'botcheck' || el.name === 'privacy') return;
            if ((el.type === 'checkbox' || el.type === 'radio') && !el.checked) return;
            if (!el.value) return;
            lines.push(fieldLabel(form, el) + ': ' + el.value);
        });
        return 'mailto:' + email + '?subject=' + encodeURIComponent(subjectOf(form)) +
            '&body=' + encodeURIComponent(lines.join('\n'));
    }

    function box(form) {
        var b = form.parentNode.querySelector('.form-notice[data-for="' + (form.id || 'f') + '"]');
        if (!b) {
            b = document.createElement('div');
            b.className = 'form-notice';
            b.setAttribute('data-for', form.id || 'f');
            b.setAttribute('role', 'status');
            b.setAttribute('aria-live', 'polite');
            form.parentNode.insertBefore(b, form);
        }
        return b;
    }

    function showOff(form, prefix) {
        var b = box(form);
        b.innerHTML = '';
        b.appendChild(document.createTextNode(prefix));
        var a = document.createElement('a');
        a.href = 'mailto:' + email; a.textContent = email;
        b.appendChild(a);
        b.appendChild(document.createTextNode('.'));
        var m = document.createElement('a');
        m.className = 'form-notice__mail';
        m.href = mailtoOf(form); m.textContent = T.mail;
        b.appendChild(document.createElement('br'));
        b.appendChild(m);
        b.classList.add('form-notice--warn');
        return m;
    }

    function init() {
        forms().forEach(function (form) {
            var k = form.querySelector('[name="access_key"]');
            if (k) k.value = key;
            if (!key) {
                showOff(form, T.off);
                // l'email già compilata segue ciò che il visitatore scrive
                var refresh = function () {
                    var m = form.parentNode.querySelector('.form-notice[data-for="' + (form.id || 'f') + '"] .form-notice__mail');
                    if (m) m.href = mailtoOf(form);
                };
                form.addEventListener('input', refresh);
                form.addEventListener('change', refresh);
            }
        });
    }

    // Fase di cattura: nessun altro gestore del modulo viene eseguito.
    window.addEventListener('submit', function (e) {
        var form = e.target;
        if (!form || !form.matches || !form.matches('form[action*="web3forms"]')) return;
        e.preventDefault();
        e.stopImmediatePropagation();
        if (!form.checkValidity()) { form.reportValidity(); return; }

        if (!key) {
            var m = showOff(form, T.off);
            m.focus();
            return;
        }
        var s = form.querySelector('[name="subject"]');
        if (s) s.value = subjectOf(form);
        var btn = form.querySelector('[type="submit"]');
        var label = btn ? btn.textContent : '';
        if (btn) { btn.disabled = true; btn.textContent = T.sending; }

        fetch('https://api.web3forms.com/submit', { method: 'POST', body: new FormData(form), headers: { 'Accept': 'application/json' } })
            .then(function (r) { return r.json(); })
            .then(function (j) {
                if (!j || !j.success) throw new Error('web3forms');
                var okId = form.getAttribute('data-success');
                var ok = okId ? document.getElementById(okId) : form.parentNode.querySelector('.newsletter__success');
                form.style.display = 'none';
                var b = box(form);
                b.classList.remove('form-notice--warn');
                if (ok) { ok.style.display = 'block'; b.textContent = ''; }
                else b.textContent = T.ok;
            })
            .catch(function () {
                if (btn) { btn.disabled = false; btn.textContent = label; }
                showOff(form, T.fail);
            });
    }, true);

    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init);
    else init();
})();
