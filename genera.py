#!/usr/bin/env python3
"""Generatore del sito baff.it.

Uso:  python3 genera.py            -> costruisce il sito in _site/
      python3 genera.py --servi    -> costruisce e lo serve su http://127.0.0.1:8080

Solo libreria standard di Python (3.9 o successivo): niente da installare, né in
locale né su Vercel. Le regole sono in CLAUDE.md; in breve:
- i contenuti delle pagine stanno in sorgente/pagine/ (stesso percorso dell'URL);
- i dati (edizioni, rassegna stampa, citazioni, menu, sito) in sorgente/dati/;
- intestazione, menu, piè di pagina, <head>, sitemap, robots e indice della ricerca
  li scrive questo file: non si correggono mai a mano in _site/.
"""
import datetime
import hashlib
import html
import json
import os
import re
import shutil
import sys

RADICE = os.path.dirname(os.path.abspath(__file__))
SORGENTE = os.path.join(RADICE, 'sorgente')
PAGINE = os.path.join(SORGENTE, 'pagine')
DATI = os.path.join(SORGENTE, 'dati')
USCITA = os.path.join(RADICE, '_site')

# Cartelle e file copiati così come sono nel sito pubblicato.
STATICI = ['css', 'js', 'fonts', 'images', 'docs', 'documenti',
           'favicon.ico', 'apple-touch-icon.png', 'BAFF_Statuto.pdf']
ESCLUSI = {'REGISTRO.csv'}
# Pagine fuori dall'indice della ricerca (nessuna al momento: le notizie ora hanno tutte una fonte).
FUORI_RICERCA = set()

# Coppie di pagine con nome diverso fra italiano e inglese.
COPPIE_SPECIALI = {'note-legali.html': 'en/legal.html', 'stampa.html': 'en/press.html'}

# Voce di menu accesa per ogni pagina (nome del file senza cartella).
MENU_PAGINA = {
    'programma': 'programma', 'news': 'programma',
    'selezione': 'film', 'giuria': 'film', 'ospiti': 'film', 'iscrivi-il-tuo-film': 'film',
    'biglietteria': 'biglietti',
    'archivio': 'archivio', 'premi': 'archivio', 'immagini': 'archivio', 'rassegna-stampa': 'archivio', 'storia': 'archivio',
    'luoghi': 'vieni', 'contatti': 'vieni', 'scuole': 'vieni',
    'stampa': 'stampa', 'press': 'stampa', 'accreditamenti': 'stampa', 'comunicati': 'stampa',
    'sponsor': 'stampa', 'sostieni': 'stampa',
}

OGGI = datetime.date.today()
MESI = ['gennaio', 'febbraio', 'marzo', 'aprile', 'maggio', 'giugno', 'luglio', 'agosto',
        'settembre', 'ottobre', 'novembre', 'dicembre']
MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August',
          'September', 'October', 'November', 'December']


def carica(nome):
    with open(os.path.join(DATI, nome), encoding='utf-8') as f:
        return json.load(f)


SITO = carica('sito.json')
MENU = carica('menu.json')
EDIZIONI = carica('edizioni.json')
RASSEGNA = carica('rassegna.json')
NOTIZIE = carica('notizie.json')
CITAZIONI = carica('citazioni.json')
ED_PER_ANNO = {e['anno']: e for e in EDIZIONI}
ERRORI = []


def esc(s):
    return html.escape(s or '', quote=True)


def data_lunga(iso, lingua='it'):
    if not iso:
        return ''
    a, m, g = [int(x) for x in iso.split('-')]
    if lingua == 'en':
        return '%d %s %d' % (g, MONTHS[m - 1], a)
    return '%d %s %d' % (g, MESI[m - 1], a)


def migliaia(n):
    return '{:,}'.format(n).replace(',', '.')


def versione(percorso):
    """Impronta del file, per forzare il rinnovo della cache quando cambia."""
    p = os.path.join(RADICE, percorso)
    with open(p, 'rb') as f:
        return hashlib.sha1(f.read()).hexdigest()[:8]


def modalita():
    ed = SITO['edizione_corrente']
    inizio = datetime.date.fromisoformat(ed['inizio'])
    fine = datetime.date.fromisoformat(ed['fine'])
    if OGGI < inizio:
        return 'prima'
    if OGGI <= fine:
        return 'durante'
    return 'dopo'


# --------------------------------------------------------------------------
# Lettura delle pagine
# --------------------------------------------------------------------------

def leggi_pagina(rel):
    with open(os.path.join(PAGINE, rel), encoding='utf-8') as f:
        t = f.read()
    fm = {}
    if t.startswith('---\n'):
        fine = t.index('\n---\n', 4)
        for riga in t[4:fine].split('\n'):
            if ':' in riga:
                k, v = riga.split(':', 1)
                fm[k.strip()] = v.strip()
        t = t[fine + 5:]
    testa = ''
    m = re.search(r'<!-- @testa -->\n(.*?)\n<!-- @fine-testa -->\n', t, re.S)
    if m:
        testa = m.group(1)
        t = t[:m.start()] + t[m.end():]
    script = ''
    m = re.search(r'<!-- @script -->\n(.*?)\n<!-- @fine-script -->\n?', t, re.S)
    if m:
        script = m.group(1)
        t = t[:m.start()] + t[m.end():]
    lingua = 'en' if rel.startswith('en/') else 'it'
    return {'rel': rel, 'fm': fm, 'testa': testa, 'corpo': t, 'script': script, 'lingua': lingua}


def tutte_le_pagine():
    out = []
    for cartella, _, files in os.walk(PAGINE):
        for f in files:
            if f.endswith('.html'):
                out.append(os.path.relpath(os.path.join(cartella, f), PAGINE).replace(os.sep, '/'))
    return sorted(out)


# --------------------------------------------------------------------------
# Collegamenti e lingua
# --------------------------------------------------------------------------

def base_di(rel):
    return '../' * rel.count('/')


def assoluto(href):
    return bool(re.match(r'^(https?:|mailto:|tel:|#|data:|javascript:)', href))


def collega(rel, radice_href):
    """Da un percorso dalla radice del sito a un collegamento relativo alla pagina."""
    if assoluto(radice_href):
        return radice_href
    return base_di(rel) + radice_href


def corrispondente(rel, esistenti):
    if rel.startswith('en/'):
        for it, en in COPPIE_SPECIALI.items():
            if en == rel:
                return it if it in esistenti else None
        it = rel[3:]
        return it if it in esistenti else None
    en = COPPIE_SPECIALI.get(rel, 'en/' + rel)
    return en if en in esistenti else None


# --------------------------------------------------------------------------
# Intestazione, menu, piè di pagina
# --------------------------------------------------------------------------

FRECCIA = ('<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
           'stroke-width="2.5" aria-hidden="true"><path d="m6 9 6 6 6-6"/></svg>')
LENTE = ('<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" '
         'stroke-width="2.2" aria-hidden="true"><circle cx="11" cy="11" r="7"/><path d="m20 20-4-4"/></svg>')


def voci_menu(lingua):
    voci = []
    for v in MENU[lingua]:
        def r(h):
            if assoluto(h):
                return h
            if lingua == 'en':
                return h[3:] if h.startswith('../') else 'en/' + h
            return h
        voci.append(dict(v, href=r(v['href']), sotto=[(e, r(h)) for e, h in v.get('sotto', [])]))
    return voci


def testata(pag, esistenti):
    rel, lingua = pag['rel'], pag['lingua']
    nome = os.path.basename(rel)[:-5]
    attiva = pag['fm'].get('menu') or MENU_PAGINA.get(nome, '')
    home = 'en/index.html' if lingua == 'en' else 'index.html'
    altra = corrispondente(rel, esistenti)
    if lingua == 'it':
        lingua_href = altra or 'en/index.html'
        lingua_txt, lingua_cod, lingua_nome = 'EN', 'en', 'English'
    else:
        lingua_href = altra or 'index.html'
        lingua_txt, lingua_cod, lingua_nome = 'IT', 'it', 'Italiano'
    t = {'it': ('Menu', 'Chiudi', 'Cerca nel sito', 'Menu principale', 'Apri il sottomenu di'),
         'en': ('Menu', 'Close', 'Search the site', 'Main menu', 'Open the submenu of')}[lingua]
    righe = []
    for v in voci_menu(lingua):
        corrente = v['chiave'] == attiva
        cls = 'menu__voce' + (' menu__voce--attiva' if corrente else '') + (' menu__voce--pulsante' if v.get('pulsante') else '')
        aria = ' aria-current="page"' if collega(rel, v['href']) == collega(rel, rel) else ''
        link = '<a class="menu__link" href="%s"%s>%s</a>' % (collega(rel, v['href']), aria, esc(v['etichetta']))
        if v['sotto']:
            idm = 'sotto-' + v['chiave']
            bott = ('<button class="menu__apri" type="button" aria-expanded="false" aria-controls="%s">'
                    '<span class="vh">%s %s</span>%s</button>' % (idm, t[4], esc(v['etichetta']), FRECCIA))
            sotto = ''.join('<li><a href="%s">%s</a></li>' % (collega(rel, h), esc(e)) for e, h in v['sotto'])
            righe.append('<li class="%s">%s%s<ul class="menu__sotto" id="%s">%s</ul></li>' % (cls, link, bott, idm, sotto))
        else:
            righe.append('<li class="%s">%s</li>' % (cls, link))
    biglietti = [v for v in voci_menu(lingua) if v.get('pulsante')][0]
    return (
        '<header class="testata" id="header">\n'
        '  <div class="testata__barra">\n'
        '    <a class="testata__logo" href="%(home)s"><img src="%(logo)s" alt="B.A. Film Festival, %(home_txt)s" width="410" height="280"></a>\n'
        '    <nav class="menu" id="menu" aria-label="%(aria_menu)s"><ul class="menu__lista">%(voci)s</ul></nav>\n'
        '    <div class="testata__azioni">\n'
        '      <a class="testata__biglietti" href="%(big_href)s">%(big_txt)s</a>\n'
        '      <button class="search-trigger testata__icona" type="button" aria-label="%(cerca)s">%(lente)s</button>\n'
        '      <a class="testata__lingua" href="%(lingua_href)s" hreflang="%(lingua_cod)s" lang="%(lingua_cod)s" title="%(lingua_nome)s">%(lingua_txt)s</a>\n'
        '      <button class="testata__menu" id="burgerBtn" type="button" aria-expanded="false" aria-controls="menu" data-apri="%(apri)s" data-chiudi="%(chiudi)s"><span class="testata__menu-segno" aria-hidden="true"></span><span class="testata__menu-testo">%(apri)s</span></button>\n'
        '    </div>\n'
        '  </div>\n'
        '</header>\n'
    ) % {
        'home': collega(rel, home), 'logo': collega(rel, 'images/logo-baff-header.png'),
        'home_txt': 'home' if lingua == 'it' else 'home page',
        'aria_menu': t[3], 'voci': ''.join(righe), 'cerca': t[2], 'lente': LENTE,
        'big_href': collega(rel, biglietti['href']), 'big_txt': esc(biglietti['etichetta']),
        'lingua_href': collega(rel, lingua_href), 'lingua_cod': lingua_cod, 'lingua_txt': lingua_txt,
        'lingua_nome': lingua_nome, 'apri': t[0], 'chiudi': t[1],
    }


def piede(pag):
    rel, lingua = pag['rel'], pag['lingua']
    colonne = MENU['piede_' + lingua]
    blocchi = []
    for titolo, voci in colonne:
        link = ''.join('<li><a href="%s">%s</a></li>' % (
            collega(rel, h if lingua == 'it' else 'en/' + h), esc(e)) for e, h in voci)
        blocchi.append('<div class="piede__col"><h2 class="piede__titolo">%s</h2><ul>%s</ul></div>' % (esc(titolo), link))
    social = ''.join('<li><a href="%s" rel="noopener noreferrer" target="_blank">%s</a></li>' % (esc(u), esc(n))
                     for n, u in SITO['social'].items())
    social += '<li><a href="%s" rel="noopener noreferrer" target="_blank">Istituto Antonioni</a></li>' % SITO['istituto_antonioni']
    blocchi.append('<div class="piede__col"><h2 class="piede__titolo">%s</h2><ul>%s</ul></div>' % (
        'Seguici' if lingua == 'it' else 'Follow us', social))
    if lingua == 'it':
        legale = [('Privacy', 'privacy.html'), ('Cookie', 'cookie.html'), ('Note legali', 'note-legali.html')]
        motto = 'Il cinema a Busto Arsizio, dal 2003.'
        diritti = '&copy; %d Associazione B.A. Film Festival, Busto Arsizio' % OGGI.year
    else:
        legale = [('Privacy', 'en/privacy.html'), ('Cookies', 'en/cookie.html'), ('Legal notes', 'en/legal.html')]
        motto = 'Cinema in Busto Arsizio, since 2003.'
        diritti = '&copy; %d B.A. Film Festival, Busto Arsizio (Italy)' % OGGI.year
    return piede_partner(pag) + (
        '<footer class="piede">\n<div class="piede__dentro">\n'
        '<div class="piede__marchio"><img src="%s" alt="B.A. Film Festival" width="600" height="409" loading="lazy">'
        '<p>%s</p><p><a href="mailto:%s">%s</a></p></div>\n'
        '<div class="piede__colonne">%s</div>\n'
        '<div class="piede__fondo"><p>%s</p><ul>%s</ul></div>\n'
        '</div>\n</footer>\n'
    ) % (collega(rel, 'images/logo-baff.png'), motto, SITO['email'], SITO['email'], ''.join(blocchi), diritti,
         ''.join('<li><a href="%s">%s</a></li>' % (collega(rel, h), e) for e, h in legale))


def cookie_e_ricerca(lingua):
    if lingua == 'it':
        testo = ('Questo sito usa solo cookie tecnici. I video di YouTube si caricano solo se li avvii tu. '
                 '<a href="%s">Privacy</a> e <a href="%s">Cookie</a>.')
        ok, no, cerca, chiudi, aiuto = 'Accetta', 'Rifiuta', 'Cerca nel sito…', 'Chiudi la ricerca', 'Scrivi per cercare: pagine, edizioni, ospiti, film.'
    else:
        testo = ('This site only uses technical cookies. YouTube videos load only if you start them. '
                 '<a href="%s">Privacy</a> and <a href="%s">Cookies</a>.')
        ok, no, cerca, chiudi, aiuto = 'Accept', 'Decline', 'Search the site…', 'Close search', 'Type to search pages, editions, guests and films.'
    return testo, ok, no, cerca, chiudi, aiuto


def json_ld_sito(pag):
    if pag['rel'] not in ('index.html', 'en/index.html'):
        return ''
    ed = SITO['edizione_corrente']
    dati = [
        {'@context': 'https://schema.org', '@type': 'Organization', 'name': 'B.A. Film Festival',
         'alternateName': 'BAFF', 'url': SITO['dominio'] + '/',
         'logo': SITO['dominio'] + '/images/icona-baff-512.png', 'email': SITO['email'],
         'sameAs': list(SITO['social'].values())},
        {'@context': 'https://schema.org', '@type': 'Festival',
         'name': 'B.A. Film Festival, %s edizione' % ed['numero'],
         'startDate': ed['inizio'], 'endDate': ed['fine'],
         'eventStatus': 'https://schema.org/EventScheduled',
         'eventAttendanceMode': 'https://schema.org/OfflineEventAttendanceMode',
         'location': {'@type': 'Place', 'name': 'Busto Arsizio',
                      'address': {'@type': 'PostalAddress', 'addressLocality': 'Busto Arsizio',
                                  'addressRegion': 'VA', 'addressCountry': 'IT'}},
         'image': SITO['dominio'] + '/images/og-baff-2026.jpg',
         'organizer': {'@type': 'Organization', 'name': 'B.A. Film Festival', 'url': SITO['dominio'] + '/'},
         'url': SITO['dominio'] + '/'},
    ]
    return '\n'.join('<script type="application/ld+json">%s</script>' % json.dumps(d, ensure_ascii=False) for d in dati)


def impagina(pag, corpo, esistenti):
    rel, lingua, fm = pag['rel'], pag['lingua'], pag['fm']
    url = SITO['dominio'] + '/' + rel
    if rel == 'index.html':
        url = SITO['dominio'] + '/'
    titolo = fm.get('titolo', 'B.A. Film Festival')
    descr = fm.get('descrizione', '')
    img = fm.get('immagine') or 'images/og-baff-2026.jpg'
    img_alt = fm.get('immagine_alt') or 'Locandina della XXIV edizione del B.A. Film Festival, 2026'
    altra = corrispondente(rel, esistenti)
    hreflang = ''
    if altra:
        it, en = (rel, altra) if lingua == 'it' else (altra, rel)
        u_it = SITO['dominio'] + ('/' if it == 'index.html' else '/' + it)
        u_en = SITO['dominio'] + '/' + en
        hreflang = ('<link rel="alternate" hreflang="it" href="%s">\n<link rel="alternate" hreflang="en" href="%s">\n'
                    '<link rel="alternate" hreflang="x-default" href="%s">\n') % (u_it, u_en, u_it)
    css = ['css/fonts.css', 'css/style.css'] + ['css/' + c.strip() for c in fm.get('css', '').split(',') if c.strip()] + ['css/sito.css']
    js = ['js/' + j.strip() for j in fm.get('js', '').split(',') if j.strip()] + ['js/main.js', 'js/search.js', 'js/leggi.js']
    b = base_di(rel)
    link_css = ''.join('<link rel="stylesheet" href="%s%s?v=%s">\n' % (b, c, versione(c)) for c in css)
    script_js = ''.join('<script src="%s%s?v=%s" defer></script>\n' % (b, j, versione(j)) for j in js)
    robots = '<meta name="robots" content="%s">\n' % esc(fm['robots']) if fm.get('robots') else ''
    testo_cookie, ok, no, cerca, chiudi, aiuto = cookie_e_ricerca(lingua)
    if lingua == 'it':
        privacy, cookie_p = 'privacy.html', 'cookie.html'
    else:
        privacy, cookie_p = 'en/privacy.html', 'en/cookie.html'
    salta = 'Vai al contenuto' if lingua == 'it' else 'Skip to content'
    corpo_classe = ' class="%s"' % esc(fm['classe']) if fm.get('classe') else ''
    return (
        '<!DOCTYPE html>\n<html lang="%(lingua)s">\n<head>\n'
        '<meta charset="UTF-8">\n<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        '<title>%(titolo)s</title>\n<meta name="description" content="%(descr)s">\n%(robots)s'
        '<link rel="canonical" href="%(url)s">\n%(hreflang)s'
        '<link rel="icon" href="/favicon.ico" sizes="any">\n<link rel="apple-touch-icon" href="/apple-touch-icon.png">\n'
        '<meta name="theme-color" content="#132c49">\n'
        '<meta property="og:type" content="website">\n<meta property="og:site_name" content="B.A. Film Festival">\n'
        '<meta property="og:title" content="%(titolo)s">\n<meta property="og:description" content="%(descr)s">\n'
        '<meta property="og:url" content="%(url)s">\n<meta property="og:image" content="%(dominio)s/%(img)s">\n'
        '<meta property="og:image:alt" content="%(img_alt)s">\n<meta property="og:locale" content="%(locale)s">\n'
        '<meta name="twitter:card" content="summary_large_image">\n<meta name="twitter:title" content="%(titolo)s">\n'
        '<meta name="twitter:description" content="%(descr)s">\n<meta name="twitter:image" content="%(dominio)s/%(img)s">\n'
        '<link rel="preload" href="%(b)sfonts/montserrat-latin-530fdd.woff2" as="font" type="font/woff2" crossorigin>\n'
        '%(css)s<script>document.documentElement.classList.add(\'js\')</script>\n%(ld)s%(testa)s'
        '</head>\n<body%(corpo_classe)s>\n'
        '<a href="#main-content" class="skip-link">%(salta)s</a>\n'
        '%(testata)s'
        '<main id="main-content">\n%(corpo)s\n</main>\n'
        '%(piede)s'
        '<div class="cookie-banner" id="cookieBanner" role="region" aria-label="Cookie">'
        '<div class="cookie-banner__container"><p class="cookie-banner__text">%(cookie)s</p>'
        '<div class="cookie-banner__actions"><button class="cookie-banner__btn cookie-banner__btn--accept" id="cookieAccept" type="button">%(ok)s</button>'
        '<button class="cookie-banner__btn cookie-banner__btn--reject" id="cookieReject" type="button">%(no)s</button></div></div></div>\n'
        '<div class="search-overlay" id="searchOverlay" role="dialog" aria-modal="true" aria-label="%(cerca_t)s">'
        '<div id="searchOverlayBackdrop" class="search-overlay__backdrop"></div><div class="search-overlay__panel">'
        '<div class="search-overlay__header"><div class="search-overlay__input-wrap">%(lente)s'
        '<input type="search" id="searchInput" class="search-overlay__input" placeholder="%(cerca_t)s" autocomplete="off" spellcheck="false" aria-label="%(cerca_t)s"></div>'
        '<button class="search-overlay__close" id="searchClose" type="button" aria-label="%(chiudi)s">'
        '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" aria-hidden="true"><path d="M18 6 6 18M6 6l12 12"/></svg></button></div>'
        '<div class="search-overlay__body" id="searchResults" data-indice="%(b)sjs/indice-ricerca.js?v=%(v_indice)s" data-base="%(b)s"><p class="search-overlay__hint">%(aiuto)s</p></div></div></div>\n'
        '%(js)s%(script)s</body>\n</html>\n'
    ) % {
        'lingua': lingua, 'titolo': esc(titolo), 'descr': esc(descr), 'robots': robots, 'url': url,
        'hreflang': hreflang, 'dominio': SITO['dominio'], 'img': esc(img), 'img_alt': esc(img_alt),
        'locale': 'it_IT' if lingua == 'it' else 'en_GB', 'b': b, 'css': link_css,
        'ld': json_ld_sito(pag) + ('\n' if json_ld_sito(pag) else ''),
        'testa': (pag['testa'] + '\n') if pag['testa'] else '', 'corpo_classe': corpo_classe, 'salta': salta,
        'testata': testata(pag, esistenti), 'corpo': corpo, 'piede': piede(pag),
        'cookie': testo_cookie % (collega(rel, privacy), collega(rel, cookie_p)), 'ok': ok, 'no': no,
        'cerca_t': cerca, 'chiudi': chiudi, 'aiuto': aiuto, 'lente': LENTE, 'v_indice': INDICE_VERSIONE[0],
        'js': script_js, 'script': (pag['script'] + '\n') if pag['script'] else '',
    }


INDICE_VERSIONE = ['0']


# --------------------------------------------------------------------------
# Testata comune delle pagine interne (campi in testa alla pagina)
#   testa_titolo, testa_sotto: titolo e riga sotto; testa_occhiello: etichetta sopra il titolo
#   briciole: «Home > index.html | Ospiti > ospiti.html | Abel Ferrara» (l'ultima voce è la pagina)
#   salti:    «Le sezioni > #sezioni | Masterclass > #masterclass» (collegamenti interni, in griglia)
# Le pagine scrivono solo i campi: la forma è una sola, qui.
# --------------------------------------------------------------------------

def voci_campo(valore):
    out = []
    for v in (valore or '').split(' | '):
        v = v.strip()
        if not v:
            continue
        if ' > ' in v:
            e, h = v.rsplit(' > ', 1)
            out.append((e.strip(), h.strip()))
        else:
            out.append((v, None))
    return out


def salti_html(voci, lingua):
    if not voci:
        return ''
    return '<ul class="salti" aria-label="%s">%s</ul>' % (
        'Vai a' if lingua == 'it' else 'Jump to',
        ''.join('<li><a href="%s">%s</a></li>' % (esc(h), e) for e, h in voci))


def briciole_html(voci, lingua):
    parti = []
    for i, (e, h) in enumerate(voci):
        if h and i < len(voci) - 1:
            parti.append('<a href="%s">%s</a>' % (esc(h), e))
        else:
            parti.append('<span aria-current="page">%s</span>' % e)
    return '<nav class="briciole" aria-label="%s">%s</nav>' % ('Percorso' if lingua == 'it' else 'Breadcrumb', ' / '.join(parti))


def testa_pagina(pag):
    fm, rel, lingua = pag['fm'], pag['rel'], pag['lingua']
    titolo = fm['testa_titolo']
    voci = voci_campo(fm.get('briciole'))
    if not voci:
        voci = [('Home', 'index.html'), (fm.get('testa_breve') or titolo, None)]
    if voci[-1][1]:
        voci.append((fm.get('testa_breve') or titolo, None))
    # voce del menu fra Home e la pagina, se manca
    nome = os.path.basename(rel)[:-5]
    chiave = fm.get('menu') or MENU_PAGINA.get(nome, '')
    voce = [v for v in MENU[lingua] if v['chiave'] == chiave]
    if len(voci) == 2 and voce and not voce[0].get('pulsante') and voce[0]['href'] != os.path.basename(rel):
        voci.insert(1, (esc(voce[0]['etichetta']), voce[0]['href']))
    sotto = '<p class="testa-pagina__sotto">%s</p>' % fm['testa_sotto'] if fm.get('testa_sotto') else ''
    occhiello = '<p class="occhiello">%s</p>\n    ' % fm['testa_occhiello'] if fm.get('testa_occhiello') else ''
    return ('<section class="testa-pagina">\n  <div class="contenitore">\n    %s\n    ' + occhiello + '<h1 class="testa-pagina__titolo">%s</h1>\n'
            '    %s\n    %s\n  </div>\n</section>\n') % (
        briciole_html(voci, lingua), titolo, sotto, salti_html(voci_campo(fm.get('salti')), lingua))


# --------------------------------------------------------------------------
# Blocchi generati dai dati (si inseriscono con <!-- @inserisci nome -->)
# --------------------------------------------------------------------------

def dimensioni(percorso):
    """Larghezza e altezza di un file WebP, PNG o JPEG letti dall'intestazione (senza librerie)."""
    with open(os.path.join(RADICE, percorso), 'rb') as f:
        d = f.read(65536)
    if d[:4] == b'RIFF' and d[8:12] == b'WEBP':
        tipo = d[12:16]
        if tipo == b'VP8 ':
            return (int.from_bytes(d[26:28], 'little') & 0x3fff, int.from_bytes(d[28:30], 'little') & 0x3fff)
        if tipo == b'VP8L':
            b = int.from_bytes(d[21:25], 'little')
            return ((b & 0x3fff) + 1, ((b >> 14) & 0x3fff) + 1)
        if tipo == b'VP8X':
            return (int.from_bytes(d[24:27], 'little') + 1, int.from_bytes(d[27:30], 'little') + 1)
    if d[:8] == b'\x89PNG\r\n\x1a\n':
        return (int.from_bytes(d[16:20], 'big'), int.from_bytes(d[20:24], 'big'))
    if d[:2] == b'\xff\xd8':
        i = 2
        while i < len(d) - 9:
            if d[i] != 0xff:
                i += 1
                continue
            m = d[i + 1]
            if m in (0xc0, 0xc1, 0xc2):
                return (int.from_bytes(d[i + 7:i + 9], 'big'), int.from_bytes(d[i + 5:i + 7], 'big'))
            i += 2 + int.from_bytes(d[i + 2:i + 4], 'big')
    raise ValueError('dimensioni non lette: ' + percorso)


def immagine(rel, src, src480, alt, larg=None, alt_=None, classe='', caricamento='lazy', sizes='100vw', priorita=False):
    """<img> con versione ridotta (-480) e grande; dimensioni lette dal file e dichiarate."""
    b = base_di(rel)
    larg, alt_ = dimensioni(src)
    srcset = ''
    if src480 and src480 != src:
        srcset = ' srcset="%s%s 480w, %s%s %dw" sizes="%s"' % (b, src480, b, src, larg, sizes)
    attr = ' fetchpriority="high"' if priorita else ''
    return '<img src="%s%s"%s width="%d" height="%d" alt="%s" loading="%s" decoding="async"%s%s>' % (
        b, src, srcset, larg, alt_, esc(alt), caricamento, attr, (' class="%s"' % classe) if classe else '')


def conta_foto():
    return sum(e.get('foto_galleria') or 0 for e in EDIZIONI)


def articoli():
    return [v for v in RASSEGNA if v['tipo'] == 'articolo']


def b_numeri(pag):
    lingua = pag['lingua']
    n_ed = len(EDIZIONI)
    voci = [('2003', 'il primo anno del festival' if lingua == 'it' else 'the first edition'),
            (str(n_ed), 'edizioni' if lingua == 'it' else 'editions'),
            (migliaia(conta_foto()), 'foto d’archivio' if lingua == 'it' else 'archive photos'),
            (str(len(articoli())), 'articoli di stampa raccolti' if lingua == 'it' else 'press articles collected')]
    return '<ul class="numeri">%s</ul>' % ''.join(
        '<li><strong>%s</strong><span>%s</span></li>' % (n, esc(t)) for n, t in voci)


def b_apertura(pag):
    rel, lingua = pag['rel'], pag['lingua']
    ed = SITO['edizione_corrente']
    pross = SITO['prossima_edizione']
    mod = modalita()
    loc = ED_PER_ANNO[ed['anno']]['copertina']
    img = immagine(rel, loc['file480'], None, loc['alt'], 800, 1120, caricamento='eager', priorita=True)
    if lingua == 'it':
        occhiello = '%s edizione &middot; %s' % (ed['numero'], ed['date_it'])
        titolo = 'A Busto il cinema si vede dalla platea'
        if mod == 'dopo':
            stato = ('<p class="apertura__stato"><strong>%s edizione conclusa.</strong> '
                     'La %s è <em>in arrivo</em>.</p>') % (ed['numero'], pross['numero'])
            azioni = [('%s edizione' % ed['numero'], '#xxiv', True), ('Archivio', 'archivio.html', False)]
        elif mod == 'durante':
            stato = '<p class="apertura__stato"><strong>Il festival è in corso.</strong></p>'
            azioni = [('Programma', 'programma.html', True), ('Biglietti', 'biglietteria.html', False)]
        else:
            stato = '<p class="apertura__stato"><strong>Dal %s.</strong></p>' % ed['date_it']
            azioni = [('Programma', 'programma.html', True), ('Biglietti', 'biglietteria.html', False)]
        didascalia = 'Locandina %d di %s' % (ed['anno'], ed['locandina_credito'])
    else:
        occhiello = '%s edition &middot; %s' % (ed['numero'], ed['date_en'])
        titolo = 'In Busto Arsizio, cinema is seen from the stalls'
        if mod == 'dopo':
            stato = ('<p class="apertura__stato"><strong>The %s edition is over.</strong> '
                     'The %s is <em>coming soon</em>.</p>') % (ed['numero'], pross['numero'])
            azioni = [('%s edition' % ed['numero'], '#xxiv', True), ('Archive', 'en/archivio.html', False)]
        else:
            stato = '<p class="apertura__stato"><strong>%s</strong></p>' % ed['date_en']
            azioni = [('Programme', 'en/programma.html', True), ('Tickets', 'en/biglietteria.html', False)]
        didascalia = '%d poster by %s' % (ed['anno'], ed['locandina_credito'])
    puls = ''.join('<a class="pulsante%s" href="%s">%s</a>' % ('' if p else ' pulsante--chiaro', collega(rel, h), esc(t))
                   for t, h, p in azioni)
    # Sul telefono: titolo a tutta larghezza, poi due colonne uguali (locandina 2:3 | stato e pulsanti)
    return (
        '<section class="apertura" aria-labelledby="apertura-titolo">\n<div class="apertura__dentro">\n'
        '<div class="apertura__testa"><p class="occhiello">%s</p>'
        '<h1 class="apertura__titolo" id="apertura-titolo">%s</h1></div>\n'
        '<figure class="apertura__locandina">%s</figure>\n'
        '<div class="apertura__lato"><p class="apertura__credito">%s</p>%s<div class="azioni">%s</div></div>\n'
        '</div>\n</section>'
    ) % (occhiello, titolo, img, didascalia, stato, puls)


def b_citazioni(pag):
    rel, lingua = pag['rel'], pag['lingua']
    voci = []
    for c in CITAZIONI:
        href = collega(rel, c['file']) if c.get('file') else collega(rel, 'rassegna-stampa.html')
        tipo = c['tipo']
        frase = esc(c['testo'])
        etichetta = ({'estratto': 'dall’articolo', 'titolo': 'titolo'} if lingua == 'it'
                     else {'estratto': 'from the article', 'titolo': 'headline'})[tipo]
        voci.append(
            '<li class="citazione citazione--%s"><blockquote><p>«%s»</p></blockquote>'
            '<p class="citazione__fonte"><cite>%s</cite>, <time datetime="%s">%s</time> &middot; %s</p>'
            '<p class="citazione__link"><a href="%s" target="_blank" rel="noopener">%s<span class="vh"> (PDF, %s)</span></a></p></li>' % (
                tipo, frase, esc(c['testata']), c['data'], data_lunga(c['data'], lingua), etichetta, href,
                'Leggi l’articolo' if lingua == 'it' else 'Read the article (Italian)', esc(c['testata'])))
    # tre citazioni in vista, le altre dietro un'apertura (testi brevi sul telefono)
    if len(voci) <= 3:
        return '<ul class="citazioni">%s</ul>' % ''.join(voci)
    altre = len(voci) - 3
    etichetta = ('Altre %d citazioni' % altre) if lingua == 'it' else ('%d more quotes' % altre)
    return ('<ul class="citazioni">%s</ul><details class="apri"><summary>%s</summary>'
            '<ul class="citazioni">%s</ul></details>') % (''.join(voci[:3]), etichetta, ''.join(voci[3:]))


def scheda_edizione(rel, e, lingua, classe='scheda-ed'):
    c = e.get('copertina')
    pagina = e['pagina'] if lingua == 'it' else e['pagina']
    if e['anno'] == SITO['edizione_corrente']['anno'] and lingua == 'en':
        pagina = 'en/programma.html'
    if c:
        img = immagine(rel, c['file480'], None, c['alt'], 480,
                       int(round(480 * c['altezza'] / c['larghezza'])) if c['file480'].endswith('-480.webp') else (1120 if 'xxiv' in c['file480'] else 480))
        img = img.replace('<img ', '<img class="scheda-ed__img scheda-ed__img--%s" ' % c['tipo'], 1)
    else:
        img = '<span class="scheda-ed__vuoto">%d</span>' % e['anno']
    etichetta = ''
    if c and c['tipo'] == 'locandina':
        etichetta = '<span class="scheda-ed__tipo">%s</span>' % ('Locandina' if lingua == 'it' else 'Poster')
    ed_txt = '%s edizione' % e['numero'] if lingua == 'it' else '%s edition' % e['numero']
    date = e.get('date') or ''
    return ('<li class="%s"><a href="%s"><span class="scheda-ed__figura">%s%s</span>'
            '<span class="scheda-ed__anno">%d</span><span class="scheda-ed__num">%s</span>'
            '%s%s</a></li>') % (
        classe, collega(rel, pagina), img, etichetta, e['anno'], ed_txt,
        '<span class="scheda-ed__date">%s</span>' % esc(date) if date and lingua == 'it' else '',
        '<span class="scheda-ed__riga">%s</span>' % esc(e['riga']) if lingua == 'it' and e.get('riga') else '')


def b_locandine(pag):
    rel, lingua = pag['rel'], pag['lingua']
    schede = ''.join(scheda_edizione(rel, e, lingua) for e in sorted(EDIZIONI, key=lambda x: -x['anno']))
    return '<ul class="striscia-ed" tabindex="0" aria-label="%s">%s</ul>' % (
        'Edizioni dal 2026 al 2003, scorri' if lingua == 'it' else 'Editions from 2026 to 2003, scroll', schede)


def b_archivio_edizioni(pag):
    rel, lingua = pag['rel'], pag['lingua']
    gruppi = [('2020-2026', 2020, 2026), ('2010-2019', 2010, 2019), ('2003-2009', 2003, 2009)]
    out = []
    for nome, da, a in gruppi:
        eds = [e for e in sorted(EDIZIONI, key=lambda x: -x['anno']) if da <= e['anno'] <= a]
        out.append('<h3 class="decennio" id="anni-%s">%s</h3><ul class="griglia-ed">%s</ul>' % (
            nome, nome, ''.join(scheda_edizione(rel, e, lingua) for e in eds)))
    return '\n'.join(out)


def b_albo(pag):
    lingua = pag['lingua']
    righe = []
    for e in sorted(EDIZIONI, key=lambda x: -x['anno']):
        a = e.get('albo')
        if not a:
            continue
        film = a['miglior_film']
        plat = esc(a['platinum']) if a['platinum'] else '<span class="nd">%s</span>' % ('non indicato' if lingua == 'it' else 'not recorded')
        fonte = {'it': {'stampa': 'pagine dell’edizione e stampa', 'sito': 'pagine dell’edizione'},
                 'en': {'stampa': 'edition pages and press', 'sito': 'edition pages'}}[lingua][a['fonte']]
        righe.append('<tr><th scope="row"><a href="%s">%d</a><span class="albo__num">%s</span></th><td>%s</td><td>%s</td><td class="albo__fonte">%s</td></tr>' % (
            collega(pag['rel'], e['pagina']), e['anno'], e['numero'], film, plat, fonte))
    if lingua == 'it':
        testa = '<tr><th scope="col">Anno</th><th scope="col">Miglior film (Premio Città di Busto Arsizio)</th><th scope="col">Premio Platinum Dino Ceccuzzi</th><th scope="col">Fonte</th></tr>'
    else:
        testa = '<tr><th scope="col">Year</th><th scope="col">Best film (City of Busto Arsizio award)</th><th scope="col">Platinum Dino Ceccuzzi award</th><th scope="col">Source</th></tr>'
    return '<div class="tabella-scorre" tabindex="0"><table class="albo"><thead>%s</thead><tbody>%s</tbody></table></div>' % (testa, ''.join(righe))


def voce_rassegna(rel, v, lingua, completa=True):
    data = '<time datetime="%s">%s</time>' % (v['data'], data_lunga(v['data'], lingua)) if v.get('data') else ''
    autore = '<span class="rs__autore">%s %s</span>' % ('di' if lingua == 'it' else 'by', esc(v['autore'])) if v.get('autore') else ''
    estratto = '<p class="rs__estratto">«%s»</p>' % esc(v['estratto']) if v.get('estratto') else ''
    if v.get('file'):
        txt = ('Apri la raccolta' if v['tipo'] == 'raccolta' else 'Leggi l’articolo') if lingua == 'it' else ('Open the collection' if v['tipo'] == 'raccolta' else 'Read the article')
        az = '<a class="rs__pdf" href="%s" target="_blank" rel="noopener">%s <span>PDF%s</span></a>' % (
            collega(rel, v['file']), txt, (' &middot; ' + esc(v['peso'])) if v.get('peso') else '')
    else:
        az = '<span class="rs__nopdf">%s</span>' % ('Solo scheda' if lingua == 'it' else 'Record only')
    testo_ricerca = ' '.join([v['testata'], v['titolo'], v.get('autore', ''), v.get('estratto', '')]).lower()
    return ('<li class="rs" data-anno="%d" data-testata="%s" data-tipo="%s" data-testo="%s">'
            '<p class="rs__meta"><span class="rs__testata">%s</span>%s</p>'
            '<h3 class="rs__titolo">%s</h3>%s%s<p class="rs__azioni">%s</p></li>') % (
        v['edizione'], esc(v['testata']), v['tipo'], esc(testo_ricerca), esc(v['testata']), data,
        esc(v['titolo']), autore and '<p class="rs__autore-p">%s</p>' % autore, estratto, az)


def b_rassegna(pag):
    """Pagina della rassegna: numeri, grafico per anno, filtri (anno, testata, ricerca), elenco."""
    rel, lingua = pag['rel'], pag['lingua']
    art = articoli()
    anni = sorted({v['edizione'] for v in RASSEGNA}, reverse=True)
    testate = {}
    for v in art:
        testate[v['testata']] = testate.get(v['testata'], 0) + 1
    per_anno = {a: sum(1 for v in art if v['edizione'] == a) for a in anni}
    massimo = max(per_anno.values())
    it = lingua == 'it'
    numeri = ('<ul class="numeri numeri--piccoli"><li><strong>%d</strong><span>%s</span></li>'
              '<li><strong>%d</strong><span>%s</span></li><li><strong>%d</strong><span>%s</span></li>'
              '<li><strong>%d</strong><span>%s</span></li></ul>') % (
        len(art), 'articoli' if it else 'articles', len(testate), 'testate' if it else 'publications',
        len(anni), 'edizioni raccontate' if it else 'editions covered',
        sum(1 for v in RASSEGNA if v['tipo'] == 'raccolta'), 'raccolte complete' if it else 'full collections')
    barre = ''.join(
        '<li><a href="#anno-%d" data-filtro-anno="%d"><span class="barre__anno">%d</span>'
        '<span class="barre__barra" style="--q:%.3f"></span><span class="barre__n">%d</span></a></li>' % (
            a, a, a, per_anno[a] / massimo, per_anno[a]) for a in anni)
    grafico = '<figure class="barre"><figcaption>%s</figcaption><ul>%s</ul></figure>' % (
        'Articoli per edizione' if it else 'Articles per edition', barre)
    principali = sorted(testate.items(), key=lambda x: (-x[1], x[0]))
    opz_anni = ''.join('<option value="%d">%d</option>' % (a, a) for a in anni)
    opz_testate = ''.join('<option value="%s">%s (%d)</option>' % (esc(t), esc(t), n) for t, n in sorted(testate.items()))
    filtri = (
        '<form class="filtri" id="filtriRassegna" role="search" onsubmit="return false">'
        '<label>%s<select id="rsAnno"><option value="">%s</option>%s</select></label>'
        '<label>%s<select id="rsTestata"><option value="">%s</option>%s</select></label>'
        '<label class="filtri__cerca">%s<input type="search" id="rsCerca" placeholder="%s"></label>'
        '<button type="button" class="pulsante pulsante--chiaro" id="rsAzzera">%s</button>'
        '<p class="filtri__esito" id="rsEsito" role="status" aria-live="polite"></p></form>') % (
        'Anno' if it else 'Year', 'Tutti' if it else 'All', opz_anni,
        'Testata' if it else 'Publication', 'Tutte' if it else 'All', opz_testate,
        'Cerca' if it else 'Search', 'titolo, testata, autore' if it else 'title, publication, author',
        'Azzera' if it else 'Reset')
    blocchi = []
    for a in anni:
        voci = [v for v in RASSEGNA if v['edizione'] == a]
        voci.sort(key=lambda v: (v['tipo'] != 'articolo', v.get('data') or ''), reverse=False)
        voci = sorted(voci, key=lambda v: v.get('data') or '', reverse=True)
        e = ED_PER_ANNO.get(a)
        sotto = (' <span>%s edizione</span>' % e['numero'] if it else ' <span>%s edition</span>' % e['numero']) if e else ''
        link_ed = ''
        if e and it:
            link_ed = '<a class="rs-anno__ed" href="%s">Pagina dell’edizione %d</a>' % (collega(rel, e['pagina']), a)
        blocchi.append('<section class="rs-anno" id="anno-%d" data-anno="%d"><div class="rs-anno__testa"><h2>%d%s</h2><p>%d %s</p>%s</div><ul class="rs-elenco">%s</ul></section>' % (
            a, a, a, sotto, len(voci), 'voci' if it else 'items', link_ed, ''.join(voce_rassegna(rel, v, lingua) for v in voci)))
    vuoto = '<p class="rs-vuoto" id="rsVuoto" hidden>%s</p>' % ('Nessun articolo corrisponde ai filtri.' if it else 'No article matches the filters.')
    principali_txt = ', '.join('%s (%d)' % (t, n) for t, n in principali[:8])
    return ('<div class="rassegna-numeri">%s%s<p class="rassegna-principali">%s %s.</p></div>%s'
            '<div class="rassegna-elenco">%s%s</div>') % (
        numeri, grafico, 'Le testate più presenti:' if it else 'Most frequent publications:', esc(principali_txt), filtri,
        ''.join(blocchi), vuoto)


def b_notizie(pag):
    """Pagina Notizie: elenco dal più recente, raggruppato per anno, con filtro per anno.
    Ogni voce ha una fonte (vecchio sito, rassegna stampa o articolo di testata); dati in notizie.json."""
    rel, lingua = pag['rel'], pag['lingua']
    it = lingua == 'it'
    etichette = {'edizione': 'Edizione' if it else 'Edition', 'annuncio': 'Annuncio' if it else 'Announcement',
                 'stampa': 'Stampa' if it else 'Press'}
    anni = sorted({n['anno'] for n in NOTIZIE}, reverse=True)
    opz = ''.join('<option value="%d">%d</option>' % (a, a) for a in anni)
    filtri = (
        '<form class="filtri filtri--notizie" id="filtriNotizie" role="search" onsubmit="return false">'
        '<label>%s<select id="nzAnno"><option value="">%s</option>%s</select></label>'
        '<button type="button" class="pulsante pulsante--chiaro" id="nzAzzera">%s</button>'
        '<p class="filtri__esito" id="nzEsito" role="status" aria-live="polite"></p></form>') % (
        'Anno' if it else 'Year', 'Tutti' if it else 'All', opz, 'Azzera' if it else 'Reset')
    blocchi = []
    for a in anni:
        voci = sorted([n for n in NOTIZIE if n['anno'] == a], key=lambda n: n['data'], reverse=True)
        e = ED_PER_ANNO.get(a)
        sotto = (' <span>%s %s</span>' % (e['numero'], 'edizione' if it else 'edition')) if e else ''
        li = []
        for n in voci:
            data = ''
            if len(n['data']) == 10:
                data = '<time datetime="%s">%s</time>' % (n['data'], data_lunga(n['data'], lingua))
            titolo = esc(n['titolo'][lingua])
            if n.get('url'):
                titolo = '<a href="%s" target="_blank" rel="noopener">%s</a>' % (esc(n['url']), titolo)
            testo = '<p class="rs__estratto nz__testo">%s</p>' % n['testo'][lingua] if n['testo'][lingua] else ''
            az = []
            if n.get('url'):
                az.append('<a class="rs__pdf" href="%s" target="_blank" rel="noopener">%s</a>' % (
                    esc(n['url']), 'Leggi l’articolo' if it else 'Read the article'))
            if n.get('pdf'):
                az.append('<a class="rs__pdf" href="%s" target="_blank" rel="noopener">%s <span>PDF</span></a>' % (
                    collega(rel, n['pdf']), 'Leggi l’articolo' if it else 'Read the article'))
            if n.get('interno'):
                if n['interno'].startswith('rassegna-stampa'):
                    et = 'Tutta la rassegna del %d' % a if it else 'Full press review %d' % a
                else:
                    et = 'Pagina dell’edizione' if it else 'Edition page (Italian)'
                az.append('<a class="rs__pdf" href="%s">%s</a>' % (collega(rel, n['interno']), et))
            li.append('<li class="rs nz" data-categoria="%s"><p class="rs__meta"><span class="rs__testata">%s</span>%s</p>'
                      '<h3 class="rs__titolo">%s</h3>%s<p class="rs__autore-p">%s: %s</p>%s</li>' % (
                n['categoria'], etichette[n['categoria']], data, titolo, testo,
                'Fonte' if it else 'Source', esc(n['fonte'][lingua]),
                '<p class="rs__azioni">%s</p>' % ' &nbsp; '.join(az) if az else ''))
        blocchi.append('<section class="rs-anno" id="anno-%d" data-anno="%d"><div class="rs-anno__testa"><h2>%d%s</h2></div>'
                       '<ul class="rs-elenco">%s</ul></section>' % (a, a, a, sotto, ''.join(li)))
    nota = ('<p class="nota-diritti"><strong>Fonti.</strong> Ogni notizia riporta la sua fonte: il vecchio sito baff.it, la rassegna stampa del festival o l’articolo di una testata. '
            'Per i comunicati ufficiali vedi la pagina <a href="comunicati.html">Comunicati</a>; per tutti gli articoli la <a href="rassegna-stampa.html">Rassegna stampa</a>.</p>' if it else
            '<p class="nota-diritti"><strong>Sources.</strong> Every item states its source: the former baff.it website, the festival press review or an article from a publication. '
            'All articles are in the <a href="rassegna-stampa.html">Press review</a>. Headlines are given in the original Italian.</p>')
    vuoto = '<p class="rs-vuoto" id="nzVuoto" hidden>%s</p>' % ('Nessuna notizia per questo anno.' if it else 'No news for this year.')
    return filtri + '<div class="rassegna-elenco">%s%s</div>%s' % (''.join(blocchi), vuoto, nota)


def b_ospiti_2026(pag):
    rel, lingua = pag['rel'], pag['lingua']
    ospiti = [
        ('Abel Ferrara', 'ospite-abel-ferrara.html', 'images/ospiti/abel-ferrara-600.webp', 1200, 800, '21 marzo, Teatro Sociale', '21 March, Teatro Sociale'),
        ('Elisabetta Sgarbi', 'ospite-elisabetta-sgarbi.html', 'images/ospiti/elisabetta-sgarbi-600.webp', 1200, 800, '23 marzo, Varese', '23 March, Varese'),
        ('Kevin B. Lee', 'ospite-kevin-b-lee.html', 'images/ospiti/kevin-lee-600.webp', 800, 1200, '26 marzo, Cinema Fratello Sole', '26 March, Cinema Fratello Sole'),
        ('Mauro Ermanno Giovanardi', 'ospite-mauro-ermanno-giovanardi.html', 'images/ospiti/mauro-giovanardi-600.webp', 1200, 912, '20 marzo, San Giovanni Bosco', '20 March, San Giovanni Bosco'),
    ]
    voci = ''.join(
        '<li class="ospite"><a href="%s">%s<span class="ospite__nome">%s</span><span class="ospite__quando">%s</span></a></li>' % (
            collega(rel, h), immagine(rel, img, None, n, w, hh, classe='ospite__img'), esc(n), esc(qi if lingua == 'it' else qe))
        for n, h, img, w, hh, qi, qe in ospiti)
    return '<ul class="ospiti-riga">%s</ul>' % voci


def b_foto(pag, chiave):
    rel, lingua = pag['rel'], pag['lingua']
    FOTO = {
        'sala': ('images/archivio/2021/11/made-in-italy-scuole-il-talento-del-calabrone-18.webp',
                 'images/archivio/2021/11/made-in-italy-scuole-il-talento-del-calabrone-18-480.webp', 1200, 800,
                 'Sala buia vista dalle ultime file: ragazzi seduti di spalle davanti allo schermo con il marchio del festival',
                 'Made in Italy Scuole, 12 novembre 2021. Foto di Matteo Scazzosi',
                 'Made in Italy Scuole, 12 November 2021. Photo by Matteo Scazzosi'),
        'musica': ('images/archivio/2018/05/giogara295355-rinvio-a-giudizio.webp',
                   'images/archivio/2018/05/giogara295355-rinvio-a-giudizio-480.webp', 1350, 899,
                   'Un chitarrista canta al microfono in una luce blu, con il leggio davanti',
                   'Concerto dei Rinvio a Giudizio, 6 maggio 2018. Foto di Giovanni Garavaglia',
                   'Rinvio a Giudizio in concert, 6 May 2018. Photo by Giovanni Garavaglia'),
        'ventennale': ('images/archivio/2022/04/ms-02986.webp', 'images/archivio/2022/04/ms-02986-480.webp', 1334, 889,
                       'Anita Caprioli accanto alla locandina della XX edizione e a una sedia da regista con la scritta Antonioni',
                       'Anita Caprioli alla XX edizione, 2 aprile 2022. Foto di Matteo Scazzosi',
                       'Anita Caprioli at the 20th edition, 2 April 2022. Photo by Matteo Scazzosi'),
    }
    src, s480, w, h, alt, did_it, did_en = FOTO[chiave]
    return '<figure class="foto-grande">%s<figcaption>%s</figcaption></figure>' % (
        immagine(rel, src, s480, alt, w, h, sizes='(min-width: 1024px) 60vw, 100vw'), esc(did_it if lingua == 'it' else did_en))


def b_rassegna_anno(pag, anno):
    """Blocco «Cosa si è scritto» di una pagina edizione."""
    rel = pag['rel']
    voci = [v for v in RASSEGNA if v['edizione'] == anno and v['tipo'] == 'articolo']
    raccolte = [v for v in RASSEGNA if v['edizione'] == anno and v['tipo'] == 'raccolta']
    if not voci and not raccolte:
        return ''
    con_estratto = [v for v in voci if v.get('estratto')]
    scelti = (con_estratto + [v for v in voci if not v.get('estratto')])[:4]
    scelti.sort(key=lambda v: v.get('data') or '')
    testate = len({v['testata'] for v in voci})
    righe = ''.join(voce_rassegna(rel, v, 'it') for v in scelti)
    if not righe and raccolte:
        righe = ''.join(voce_rassegna(rel, v, 'it') for v in raccolte[:3])
    riepilogo = '%d articoli di %d testate' % (len(voci), testate) if voci else '%d raccolte complete' % len(raccolte)
    return ('<section class="blocco blocco--chiaro" id="stampa-%d"><div class="contenitore">'
            '<h2 class="titolo-sezione">Cosa si è scritto</h2><p class="sottotitolo">%s nella rassegna stampa del %d.</p>'
            '<ul class="rs-elenco rs-elenco--breve">%s</ul>'
            '<p><a class="pulsante pulsante--chiaro" href="%s">Tutta la rassegna %d</a></p></div></section>') % (
        anno, riepilogo, anno, righe, collega(rel, 'rassegna-stampa.html#anno-%d' % anno), anno)


# --------------------------------------------------------------------------
# COMPONENTI COMUNI (dicembre 2026, ramo design-completo)
# Regola: ogni dato ripetuto o numerico va in un componente, mai in un paragrafo.
#   c_cifre       riquadri con cifra grande ed etichetta
#   c_barre       barre orizzontali dai dati, con la tabella dei dati sotto
#   c_ripartizione barre a segmenti (per anno e per voce), legenda e tabella
#   c_premi       albo d'oro / premi: vincitori in evidenza, poi schede; filtri
#   c_persone     persone con ritratto 2:3 o iniziali
#   c_documenti   documenti scaricabili (titolo, data, peso, pulsante)
#   c_domande     domande frequenti a fisarmonica
#   c_loghi       loghi in celle 3:2, per livello
#   c_cronologia  cronologia delle edizioni
# --------------------------------------------------------------------------

PREMI = carica('premi.json')
NUMERI_ED = {int(k): v for k, v in carica('numeri-edizioni.json').items()}
CONTRIBUTI = carica('contributi.json')
SPONSOR = carica('sponsor.json')
STORIA = carica('storia.json')
PERSONE = carica('persone.json')

CATEGORIE_PREMI = [
    ('film', 'Miglior film', 'Best film'), ('platinum', 'Alla carriera (Platinum)', 'Career award (Platinum)'),
    ('regia', 'Regia', 'Direction'), ('interpreti', 'Attrici e attori', 'Actors'),
    ('opera-prima', 'Opera prima', 'First feature'), ('mestieri', 'Sceneggiatura e mestieri', 'Writing and crafts'),
    ('documentari', 'Documentari', 'Documentaries'), ('animazione', 'Animazione', 'Animation'),
    ('corti', 'Cortometraggi', 'Short films'), ('scuole', 'Scuole e pubblico', 'Schools and audience'),
    ('speciali', 'Premi speciali', 'Special awards'),
]
NOME_CAT = {c: (i, e) for c, i, e in CATEGORIE_PREMI}


def euro(n):
    return '€ ' + migliaia(n)


def iniziali(nome):
    parti = [p for p in re.split(r'[\s\-]+', re.sub(r'\(.*?\)|\b(Avv|Dott|s\.n\.c)\.?', '', nome)) if p and p[0].isalpha()]
    if not parti:
        return '·'
    if len(parti) == 1:
        return parti[0][:2].upper()
    return (parti[0][0] + parti[-1][0]).upper()


def c_cifre(voci, piccole=False, classe=''):
    """voci: [(cifra, etichetta)] -> riquadri con cifra grande."""
    return '<ul class="numeri%s%s">%s</ul>' % (' numeri--piccoli' if piccole else '', (' ' + classe) if classe else '', ''.join(
        '<li><strong>%s</strong><span>%s</span></li>' % (n, t) for n, t in voci))


def tabella_dati(intestazioni, righe, didascalia):
    """Tabella dei dati di un grafico (sempre presente, anche per chi non vede il grafico)."""
    th = ''.join('<th scope="col">%s</th>' % h for h in intestazioni)
    tr = ''.join('<tr><th scope="row">%s</th>%s</tr>' % (r[0], ''.join('<td>%s</td>' % c for c in r[1:])) for r in righe)
    return '<table class="tabella-dati"><caption class="vh">%s</caption><thead><tr>%s</tr></thead><tbody>%s</tbody></table>' % (didascalia, th, tr)


def c_barre(titolo, righe, lingua, intestazioni, nota='', id_=''):
    """righe: [(etichetta, valore numerico, testo del valore)]. Barre in HTML/CSS, tabella sotto."""
    mx = max(v for _, v, _ in righe) or 1
    barre = ''.join('<li><span class="grafico__et">%s</span><span class="grafico__barra" style="--q:%.3f"></span>'
                    '<span class="grafico__val">%s</span></li>' % (e, v / mx, t) for e, v, t in righe)
    dati = tabella_dati(intestazioni, [(e, t) for e, v, t in righe], titolo)
    return ('<figure class="grafico"%s><figcaption class="grafico__titolo">%s</figcaption>'
            '<ul class="grafico__barre" aria-hidden="true">%s</ul>%s'
            '<details class="grafico__dati"><summary>%s</summary>%s</details></figure>') % (
        (' id="%s"' % id_) if id_ else '', titolo, barre,
        '<p class="grafico__nota">%s</p>' % nota if nota else '',
        'Dati del grafico in tabella' if lingua == 'it' else 'Chart data as a table', dati)


def c_ripartizione(titolo, gruppi, voci, valori, lingua, formato=str, nota=''):
    """gruppi: righe (es. anni); voci: segmenti (es. enti, nell'ordine della legenda);
    valori[(gruppo, voce)] = numero. Barre a segmenti proporzionali al totale più alto."""
    tot = {g: sum(valori.get((g, v), 0) for v in voci) for g in gruppi}
    mx = max(tot.values()) or 1
    righe = []
    for g in gruppi:
        seg = ''.join('<span class="ripart__seg ripart__seg--%d" style="--q:%.4f" title="%s: %s"></span>' % (
            i, valori.get((g, v), 0) / mx, esc(v), formato(valori.get((g, v), 0))) for i, v in enumerate(voci) if valori.get((g, v)))
        righe.append('<li><span class="grafico__et">%s</span><span class="ripart__barra">%s</span><span class="grafico__val">%s</span></li>' % (
            g, seg, formato(tot[g])))
    legenda = ''.join('<li><span class="ripart__seg ripart__seg--%d" aria-hidden="true"></span>%s</li>' % (i, esc(v)) for i, v in enumerate(voci))
    intest = ['Anno' if lingua == 'it' else 'Year'] + [esc(v) for v in voci] + ['Totale' if lingua == 'it' else 'Total']
    dati = tabella_dati(intest, [[str(g)] + [formato(valori.get((g, v), 0)) if valori.get((g, v)) else '–' for v in voci] + [formato(tot[g])] for g in gruppi], titolo)
    return ('<figure class="grafico grafico--ripart"><figcaption class="grafico__titolo">%s</figcaption>'
            '<ul class="ripart__legenda">%s</ul><ul class="grafico__barre" aria-hidden="true">%s</ul>%s'
            '<details class="grafico__dati"><summary>%s</summary>%s</details></figure>') % (
        titolo, legenda, ''.join(righe), '<p class="grafico__nota">%s</p>' % nota if nota else '',
        'Dati del grafico in tabella' if lingua == 'it' else 'Chart data as a table', dati)


def scheda_premio(p, lingua, con_anno=False):
    nome = esc(p['premio'])
    anno = '<span class="premio__anno">%d</span>' % p['anno'] if con_anno else ''
    mot = '<p class="premio__motivazione">«%s»</p>' % esc(p['motivazione']) if p.get('motivazione') else ''
    vinc = p['vincitore'] or '<span class="nd">%s</span>' % ('non indicato' if lingua == 'it' else 'not recorded')
    return '<li class="premio%s" data-categoria="%s" data-anno="%d">%s<p class="premio__nome">%s</p><p class="premio__vincitore">%s</p>%s</li>' % (
        ' premio--evidenza' if p.get('evidenza') else '', p['categoria'], p['anno'], anno, nome, vinc, mot)


def c_premi(lista, lingua, titolo_id='', apri=True):
    """apri=False: le schede oltre ai vincitori in evidenza stanno dietro un'apertura (pagina dell'albo)."""
    """Premi di un'edizione: prima i vincitori in evidenza (miglior film, carriera), poi le schede per categoria."""
    if not lista:
        return ''
    ev = [p for p in lista if p.get('evidenza')]
    altri = [p for p in lista if not p.get('evidenza')]
    ordine = {c: i for i, (c, _, _) in enumerate(CATEGORIE_PREMI)}
    altri.sort(key=lambda p: ordine.get(p['categoria'], 99))
    out = '<div class="premi">'
    if ev:
        out += '<ul class="premi__evidenza">%s</ul>' % ''.join(scheda_premio(p, lingua) for p in ev)
    if altri:
        elenco = '<ul class="premi__elenco">%s</ul>' % ''.join(scheda_premio(p, lingua) for p in altri)
        if not apri and ev:
            n = len(altri)
            elenco = '<details class="apri premi__altri"><summary>%s</summary>%s</details>' % (
                (('Altri %d premi' % n) if n > 1 else 'Un altro premio') if lingua == 'it' else (('%d more awards' % n) if n > 1 else 'One more award'), elenco)
        out += elenco
    return out + '</div>'


def c_persone(lista, lingua='it', piccole=False):
    """lista: [{nome, ruolo, img?, href?}] -> ritratto 2:3 se c'è, altrimenti le iniziali."""
    voci = []
    for p in lista:
        if p.get('img'):
            fig = '<span class="persona__ritratto">%s</span>' % p['img']
        else:
            fig = '<span class="persona__ritratto persona__ritratto--iniziali" aria-hidden="true">%s</span>' % iniziali(p['nome'])
        nome = esc(p['nome'])
        if p.get('href'):
            nome = '<a href="%s">%s</a>' % (p['href'], nome)
        ruolo = '<span class="persona__ruolo">%s</span>' % p['ruolo'] if p.get('ruolo') else ''
        voci.append('<li class="persona">%s<span class="persona__testo"><span class="persona__nome">%s</span>%s</span></li>' % (fig, nome, ruolo))
    return '<ul class="persone%s">%s</ul>' % (' persone--piccole' if piccole else '', ''.join(voci))


def peso_file(percorso):
    n = os.path.getsize(os.path.join(RADICE, percorso))
    if n >= 1024 * 1024:
        return ('%.1f MB' % (n / 1024 / 1024)).replace('.', ',')
    return '%d KB' % max(1, round(n / 1024))


def c_documenti(lista, rel, lingua):
    """lista: [{titolo, file, data?, nota?, pagina?}] -> elenco con tipo, data, peso e pulsante."""
    voci = []
    for d in lista:
        est = d['file'].rsplit('.', 1)[-1].upper()
        meta = [x for x in [data_lunga(d['data'], lingua) if d.get('data') else '', '%s · %s' % (est, peso_file(d['file']))] if x]
        extra = '<a class="link-freccia" href="%s">%s</a>' % (collega(rel, d['pagina']), 'Leggi online' if lingua == 'it' else 'Read online') if d.get('pagina') else ''
        voci.append('<li class="documento"><span class="documento__tipo" aria-hidden="true">%s</span>'
                    '<div class="documento__testo"><h3 class="documento__titolo">%s</h3><p class="documento__meta">%s</p>%s</div>'
                    '<div class="documento__azioni"><a class="pulsante pulsante--chiaro" href="%s" download>%s<span class="vh"> %s (%s)</span></a>%s</div></li>' % (
                        est, esc(d['titolo']), ' &middot; '.join(meta), '<p class="documento__nota">%s</p>' % d['nota'] if d.get('nota') else '',
                        collega(rel, d['file']), 'Scarica' if lingua == 'it' else 'Download', esc(d['titolo']), est, extra))
    return '<ul class="documenti">%s</ul>' % ''.join(voci)


def c_domande(lista):
    """lista: [(domanda, risposta html)] -> fisarmonica."""
    return '<div class="domande">%s</div>' % ''.join(
        '<details class="domanda"><summary>%s</summary><div class="domanda__risposta">%s</div></details>' % (d, r) for d, r in lista)


def logo_html(rel, s, lingua):
    nome = s.get('nome_en') if lingua == 'en' and s.get('nome_en') else s['nome']
    w, h = dimensioni(s['logo'])
    # stessa altezza ottica: area uguale per tutti i marchi (larghezza = 50% x radice del rapporto, al massimo 100%)
    larg = min(100, 50 * (w / h) ** 0.5)
    img = '<img src="%s" alt="%s" width="%d" height="%d" loading="lazy" decoding="async" style="--w:%d%%">' % (collega(rel, s['logo']), esc(nome), w, h, larg)
    if s.get('url'):
        return '<li class="logo"><a href="%s" target="_blank" rel="noopener noreferrer">%s<span class="vh"> (%s)</span></a></li>' % (
            esc(s['url']), img, 'sito esterno' if lingua == 'it' else 'external website')
    return '<li class="logo">%s</li>' % img


def sponsor_di(livelli=None, anno=None):
    out = []
    for l in SPONSOR['livelli']:
        if livelli and l['chiave'] not in livelli:
            continue
        voci = [s for s in SPONSOR['sponsor'] if s['livello'] == l['chiave'] and (anno is None or anno in s['anni'])]
        if voci:
            out.append((l, voci))
    return out


def c_loghi(rel, lingua, livelli=None, anno=None, titoli=True, misura='', intestazione='h3'):
    """Loghi per livello in celle 3:2; i livelli principali hanno celle più grandi."""
    blocchi = []
    for l, voci in sponsor_di(livelli, anno):
        cls = 'loghi loghi--%s%s' % (l['chiave'], (' loghi--' + misura) if misura else '')
        tit = '<%s class="loghi__titolo">%s</%s>' % (intestazione, l[lingua], intestazione) if titoli else ''
        blocchi.append('<div class="loghi-livello">%s<ul class="%s">%s</ul></div>' % (tit, cls, ''.join(logo_html(rel, s, lingua) for s in voci)))
    return ''.join(blocchi)


def c_cronologia(rel, lingua):
    """Cronologia delle edizioni: anno, numero, date, fatti principali (storia.json), copertina e numeri."""
    voci = []
    for s in STORIA:
        a = s['anno']
        e = ED_PER_ANNO.get(a, {})
        c = e.get('copertina')
        fig = ''
        if c:
            src = c['file480']
            fig = '<span class="crono__img crono__img--%s">%s</span>' % (c['tipo'], immagine(rel, src, None, c['alt'], None, None))
        det = ''.join('<li class="crono__fatto crono__fatto--%s">%s</li>' % (d['tipo'], d['testo']) for d in s['dettagli'])
        sp = ''
        n = NUMERI_ED.get(a)
        if n:
            spv = [v for v in n['voci'] if v['t'].startswith('spettatori')]
            if spv:
                sp = '<li class="crono__fatto crono__fatto--numero"><strong>%s</strong> spettatori</li>' % spv[0]['n']
        pagina = 'programma.html' if a == SITO['edizione_corrente']['anno'] else e.get('pagina', 'archivio.html')
        voci.append('<li class="crono__voce" id="anno-%d"><div class="crono__segno"><span class="crono__anno">%d</span>'
                    '<span class="crono__num">%s</span></div><div class="crono__corpo">%s<div class="crono__testo">'
                    '<ul class="crono__fatti">%s%s</ul><a class="link-freccia" href="%s">%s %d</a></div></div></li>' % (
                        a, a, '%s edizione' % e.get('numero', '') if lingua == 'it' else '%s edition' % e.get('numero', ''),
                        fig, det, sp, collega(rel, pagina),
                        ('Il programma' if a == SITO['edizione_corrente']['anno'] else 'L’edizione') if lingua == 'it' else 'Edition', a))
    return '<ol class="crono">%s</ol>' % ''.join(voci)


# ---------- inserti che usano i componenti ----------

def anno_pagina(pag):
    return int(pag['fm'].get('anno') or SITO['edizione_corrente']['anno'])


def b_numeri_edizione(pag):
    n = NUMERI_ED.get(anno_pagina(pag))
    if not n:
        return ''
    voci = []
    for v in n['voci']:
        t, _, det = v['t'].partition(':')
        voci.append((v['n'], esc(t.strip()) + ('<small>%s</small>' % det.strip() if det.strip() else '')))
    altro = ''
    if n['altro']:
        altro = '<p class="numeri__altro"><strong>E inoltre:</strong> %s.</p>' % esc('; '.join(n['altro']))
    return '<h3 class="titolo-piccolo" id="numeri-%d">I numeri del festival</h3>%s%s' % (
        anno_pagina(pag), c_cifre(voci, piccole=True, classe='numeri--edizione'), altro)


def b_ospiti_edizione(pag):
    n = NUMERI_ED.get(anno_pagina(pag))
    if not n or not n['ospiti']:
        return ''
    visti, voci = set(), []
    for o in n['ospiti']:
        if o.lower() in visti:
            continue
        visti.add(o.lower())
        voci.append({'nome': o})
    return '<h3 class="titolo-piccolo" id="ospiti-%d">Ospiti <span class="conta">%d</span></h3>%s' % (
        anno_pagina(pag), len(voci), c_persone(voci, piccole=True))


def b_premi_edizione(pag):
    anno = anno_pagina(pag)
    lista = [p for p in PREMI if p['anno'] == anno]
    if not lista:
        return ''
    return ('<h3 class="titolo-piccolo" id="premi-%d">I premiati <span class="conta">%d</span></h3>%s'
            '<p><a class="link-freccia" href="%s">Albo d’oro di tutte le edizioni</a></p>') % (
        anno, len(lista), c_premi(lista, 'it'), collega(pag['rel'], 'premi.html#anno-%d' % anno))


def b_albo_schede(pag):
    """Archivio: una scheda per anno con il miglior film e il premio alla carriera in evidenza."""
    rel, lingua = pag['rel'], pag['lingua']
    it = lingua == 'it'
    voci = []
    for e in sorted(EDIZIONI, key=lambda x: -x['anno']):
        a = e.get('albo')
        if not a:
            continue
        plat = esc(a['platinum']) if a['platinum'] else '<span class="nd">%s</span>' % ('non indicato' if it else 'not recorded')
        voci.append('<li class="albo-anno"><a href="%s"><span class="albo-anno__testa"><span class="albo-anno__anno">%d</span>'
                    '<span class="albo-anno__num">%s</span></span><span class="albo-anno__et">%s</span>'
                    '<span class="albo-anno__film">%s</span><span class="albo-anno__et">%s</span><span class="albo-anno__plat">%s</span></a></li>' % (
                        collega(rel, 'premi.html' if it else 'en/premi.html') + '#anno-%d' % e['anno'], e['anno'],
                        '%s edizione' % e['numero'] if it else '%s edition' % e['numero'],
                        'Miglior film' if it else 'Best film', a['miglior_film'],
                        'Premio alla carriera' if it else 'Career award', plat))
    return '<ul class="albo-anni">%s</ul>' % ''.join(voci)


def b_premi_tutti(pag):
    """Pagina dell'albo d'oro: numeri, grafico, filtri, premi per anno."""
    rel, lingua = pag['rel'], pag['lingua']
    it = lingua == 'it'
    anni = sorted({p['anno'] for p in PREMI}, reverse=True)
    per_anno = {a: sum(1 for p in PREMI if p['anno'] == a) for a in anni}
    vinc_carriera = [p for p in PREMI if p['categoria'] == 'platinum']
    cifre = c_cifre([(str(len(PREMI)), 'premi documentati' if it else 'awards recorded'),
                     (str(len(anni)), 'edizioni con i premiati' if it else 'editions with winners'),
                     (str(len({p['anno'] for p in vinc_carriera})), 'premi alla carriera' if it else 'career awards'),
                     (str(len({p['premio'].split('–')[0].strip() for p in PREMI})), 'nomi di premio diversi' if it else 'different award names')], piccole=True)
    grafico = c_barre('Premi documentati per edizione' if it else 'Awards recorded per edition',
                      [(str(a), per_anno[a], str(per_anno[a])) for a in sorted(anni)], lingua,
                      ['Edizione' if it else 'Edition', 'Premi' if it else 'Awards'],
                      nota=('Conteggio dei premi riportati nelle pagine delle edizioni; per alcuni anni l’elenco originale è incompleto.' if it else
                            'Count of the awards listed on the edition pages; for some years the original list is incomplete.'))
    opz_a = ''.join('<option value="%d">%d</option>' % (a, a) for a in anni)
    opz_c = ''.join('<option value="%s">%s</option>' % (c, i if it else e) for c, i, e in CATEGORIE_PREMI)
    filtri = ('<form class="filtri filtri--premi" id="filtriPremi" role="search" onsubmit="return false">'
              '<label>%s<select id="prAnno"><option value="">%s</option>%s</select></label>'
              '<label>%s<select id="prCat"><option value="">%s</option>%s</select></label>'
              '<label class="filtri__cerca">%s<input type="search" id="prCerca" placeholder="%s"></label>'
              '<button type="button" class="pulsante pulsante--chiaro" id="prAzzera">%s</button>'
              '<p class="filtri__esito" id="prEsito" role="status" aria-live="polite"></p></form>') % (
        'Anno' if it else 'Year', 'Tutti' if it else 'All', opz_a, 'Categoria' if it else 'Category', 'Tutte' if it else 'All', opz_c,
        'Cerca' if it else 'Search', 'film, attore, premio' if it else 'film, actor, award', 'Azzera' if it else 'Reset')
    blocchi = []
    for a in anni:
        e = ED_PER_ANNO.get(a)
        lista = [p for p in PREMI if p['anno'] == a]
        link = '<a class="link-freccia" href="%s">%s</a>' % (collega(rel, e['pagina']), 'Pagina dell’edizione' if it else 'Edition page (Italian)') if e else ''
        blocchi.append('<section class="premi-anno" id="anno-%d" data-anno="%d"><div class="premi-anno__testa"><h2>%d <span>%s</span></h2>'
                       '<p>%d %s</p>%s</div>%s</section>' % (
                           a, a, a, ('%s edizione' % e['numero'] if it else '%s edition' % e['numero']) if e else '',
                           len(lista), 'premi' if it else 'awards', link, c_premi(lista, lingua, apri=False)))
    vuoto = '<p class="rs-vuoto" id="prVuoto" hidden>%s</p>' % ('Nessun premio corrisponde ai filtri.' if it else 'No award matches the filters.')
    nota = ('<p class="nota-arrivo">%s</p>' % ('I nomi dei premi e dei premiati sono quelli delle pagine delle edizioni, senza correzioni di merito.' if it else
                                               'Award and winner names are given in Italian, as on the edition pages.'))
    return ('<div class="contenitore">%s%s%s</div><div class="contenitore premi-tutti">%s%s</div>') % (
        cifre, grafico, filtri + nota, ''.join(blocchi), vuoto)


def b_spettatori(pag):
    it = pag['lingua'] == 'it'
    righe = []
    for a in sorted(NUMERI_ED):
        for v in NUMERI_ED[a]['voci']:
            if v['t'].startswith('spettatori'):
                righe.append((str(a), int(v['n'].replace('.', '')), v['n']))
    return c_barre('Spettatori per edizione' if it else 'Audience per edition', righe, pag['lingua'],
                   ['Edizione' if it else 'Edition', 'Spettatori' if it else 'Audience'],
                   nota=('Dati delle pagine delle edizioni; dal 2021 il numero di spettatori non è stato pubblicato.' if it else
                         'Figures from the edition pages; audience figures have not been published since 2021.'))


ENTI_ORDINE = ['Comune di Busto Arsizio', 'Regione Lombardia', 'Ministero della Cultura']


def contributi_valori():
    val = {}
    for c in CONTRIBUTI['elenco']:
        val[(c['anno'], c['ente'])] = val.get((c['anno'], c['ente']), 0) + c['importo']
    anni = sorted({c['anno'] for c in CONTRIBUTI['elenco']}, reverse=True)
    return anni, val


def b_contributi_cifre(pag):
    it = pag['lingua'] == 'it'
    anni, val = contributi_valori()
    tot = {a: sum(v for (aa, _), v in val.items() if aa == a) for a in anni}
    return c_cifre([(euro(tot[a]), ('contributi pubblici incassati nel %d' if it else 'public funding received in %d') % a) for a in anni] +
                   [(str(len(ENTI_ORDINE)), 'enti pubblici: Comune, Regione, Ministero' if it else 'public bodies: city, region, ministry')], piccole=True)


def b_contributi_grafico(pag):
    it = pag['lingua'] == 'it'
    anni, val = contributi_valori()
    voci = ENTI_ORDINE if it else ENTI_ORDINE
    return c_ripartizione('Contributi pubblici per anno di incasso e per ente' if it else 'Public funding by year received and by body',
                          anni, voci, val, pag['lingua'], formato=euro,
                          nota=('Importi incassati nell’anno (aiuti di Stato, L. 124/2017). Fonte: dati pubblicati dall’associazione.' if it else
                                'Amounts received in the year (State aid, Italian Law 124/2017).'))


def b_contributi_tabelle(pag):
    """Tabelle per anno (sul telefono ogni riga diventa una scheda)."""
    it = pag['lingua'] == 'it'
    out = []
    anni, _ = contributi_valori()
    for a in anni:
        righe = [c for c in CONTRIBUTI['elenco'] if c['anno'] == a]
        tr = ''.join('<tr><td>%s</td><td class="trasparenza-table__amount">%s</td><td>%s</td><td>%s</td></tr>' % (
            esc(c['ente']), euro(c['importo']), '; '.join('%s il %s' % (euro(i['importo']), data_lunga(i['data'], pag['lingua'])) for i in c['incassi']),
            esc(c['causale']) + ' (' + esc(c['natura']) + ')') for c in righe)
        out.append('<h3 class="titolo-piccolo" id="contributi-%d">%d <span class="conta">%s</span></h3>'
                   '<div class="trasparenza-table-wrap"><table class="trasparenza-table"><thead><tr><th>%s</th><th>%s</th><th>%s</th><th>%s</th></tr></thead><tbody>%s</tbody></table></div>' % (
                       a, a, euro(sum(c['importo'] for c in righe)), 'Ente' if it else 'Body', 'Importo' if it else 'Amount',
                       'Incassi' if it else 'Payments', 'Causale' if it else 'Purpose', tr))
    prima = CONTRIBUTI.get('pubblicati_prima') or []
    if prima:
        tr = ''.join('<tr><td>%s</td><td class="trasparenza-table__amount">%s</td><td>%s</td><td>%s</td></tr>' % (
            esc(c['ente']), euro(c['importo']), data_lunga(c['data'], pag['lingua']), esc(c['causale'])) for c in prima)
        out.append('<h3 class="titolo-piccolo" id="contributi-precedenti">%s</h3><p class="sottotitolo">%s</p>'
                   '<div class="trasparenza-table-wrap"><table class="trasparenza-table"><thead><tr><th>Ente</th><th>Importo</th><th>Data</th><th>Causale</th></tr></thead><tbody>%s</tbody></table></div>' % (
                       'Pubblicati in precedenza (B.A. Film Factory, 2022-2023)', 'Righe della precedente pagina Trasparenza, riportate come erano.', tr))
    return ''.join(out)


def b_cronologia(pag):
    return c_cronologia(pag['rel'], pag['lingua'])


def b_consiglio(pag):
    return c_persone([{'nome': n, 'ruolo': r} for n, r in PERSONE['consiglio']])


def b_staff(pag):
    out = []
    for g in PERSONE['staff']:
        out.append('<h3 class="titolo-piccolo">%s</h3>%s' % (g['gruppo'], c_persone([{'nome': n, 'ruolo': r} for n, r in g['persone']])))
    out.append('<h3 class="titolo-piccolo">Si ringraziano</h3>%s' % c_persone(
        [{'nome': n, 'ruolo': r} for n, r in PERSONE['ringraziamenti']], piccole=True))
    return ''.join(out)


def b_giuria(pag):
    it = pag['lingua'] == 'it'
    out = []
    for g in PERSONE['giuria_2026']:
        out.append('<h3 class="titolo-piccolo">%s</h3>%s' % (g['gruppo'] if it else g['gruppo_en'], c_persone(
            [{'nome': p[0], 'ruolo': p[1] if it else p[2]} for p in g['persone']])))
    return ''.join(out)


DOCUMENTI_ISTITUZIONALI = [
    {'titolo': 'Statuto dell’Associazione B.A. Film Festival', 'titolo_en': 'Articles of association (Italian)', 'file': 'BAFF_Statuto.pdf', 'pagina': 'statuto.html'},
]


def b_documenti_istituzionali(pag):
    it = pag['lingua'] == 'it'
    lista = [dict(d, titolo=d['titolo'] if it else d['titolo_en']) for d in DOCUMENTI_ISTITUZIONALI]
    return c_documenti(lista, pag['rel'], pag['lingua'])


def b_ospiti_storici(pag):
    """Tutti gli ospiti dalle pagine delle edizioni, per anno."""
    it = pag['lingua'] == 'it'
    righe = []
    tot = set()
    for a in sorted(NUMERI_ED, reverse=True):
        nomi = []
        for o in NUMERI_ED[a]['ospiti']:
            if o not in nomi:
                nomi.append(o)
        if not nomi:
            continue
        tot.update(n.lower() for n in nomi)
        e = ED_PER_ANNO[a]
        righe.append('<li class="ospiti-anno"><a class="ospiti-anno__anno" href="%s">%d</a><ul class="nomi">%s</ul></li>' % (
            collega(pag['rel'], e['pagina']), a, ''.join('<li>%s</li>' % esc(n) for n in nomi)))
    return '%s<ul class="ospiti-anni">%s</ul>' % (
        c_cifre([(str(len(tot)), 'ospiti nelle pagine delle edizioni' if it else 'guests on the edition pages'),
                 (str(len(righe)), 'edizioni con l’elenco degli ospiti' if it else 'editions with a guest list')], piccole=True), ''.join(righe))


def b_sponsor_pagina(pag):
    """Pagina dei partner: livelli, cosa offrono, loghi."""
    rel, lingua = pag['rel'], pag['lingua']
    it = lingua == 'it'
    out = []
    for l, voci in sponsor_di():
        out.append('<section class="livello" id="livello-%s"><div class="livello__testa"><h3 class="titolo-piccolo">%s <span class="conta">%d</span></h3>'
                   '<p>%s</p></div><ul class="loghi loghi--%s">%s</ul></section>' % (
                       l['chiave'], l[lingua], len(voci), l['offre_' + lingua], l['chiave'], ''.join(logo_html(rel, s, lingua) for s in voci)))
    return ''.join(out)


def b_sponsor_livelli(pag):
    """Riepilogo dei livelli (per Sostieni): nome, cosa offre, quanti partner."""
    it = pag['lingua'] == 'it'
    voci = ''.join('<li><h3>%s</h3><p>%s</p><p class="livelli__n">%d %s</p></li>' % (
        l['it' if it else 'en'], l['offre_' + pag['lingua']], len(v), 'partner' if it else 'partners') for l, v in sponsor_di())
    return '<ul class="scheda-info livelli">%s</ul>' % voci


def b_sponsor_fascia(pag):
    """Home: fascia dei partner sopra il piè, per livello, i principali più grandi."""
    rel, lingua = pag['rel'], pag['lingua']
    it = lingua == 'it'
    corrente = SITO['edizione_corrente']['anno']
    primi = c_loghi(rel, lingua, ['main', 'istituzionali'], corrente, misura='grandi')
    altri = c_loghi(rel, lingua, ['partner', 'media', 'tecnici', 'culturali'], corrente)
    return ('<section class="blocco fascia-partner" aria-labelledby="partner-titolo"><div class="contenitore">'
            '<p class="occhiello">%s</p><h2 class="titolo-sezione" id="partner-titolo">%s</h2>%s%s'
            '<p class="azioni"><a class="pulsante pulsante--chiaro" href="%s">%s</a><a class="link-freccia" href="%s">%s</a></p></div></section>') % (
        ('%s edizione' % SITO['edizione_corrente']['numero']) if it else ('%s edition' % SITO['edizione_corrente']['numero']),
        'Con il sostegno di' if it else 'With the support of', primi, altri,
        collega(rel, 'sponsor.html' if it else 'en/sponsor.html'), 'Tutti i partner' if it else 'All partners',
        collega(rel, 'sostieni.html' if it else 'en/sostieni.html'), 'Diventa partner' if it else 'Become a partner')


def b_sponsor_anno(pag, livelli=None, titolo=None):
    rel, lingua = pag['rel'], pag['lingua']
    anno = anno_pagina(pag)
    corpo = c_loghi(rel, lingua, livelli, anno, misura='compatti')
    if not corpo:
        return ''
    it = lingua == 'it'
    return ('<section class="blocco blocco--chiaro sostegno" aria-labelledby="sostegno-%d"><div class="contenitore">'
            '<h2 class="titolo-piccolo" id="sostegno-%d">%s</h2>%s<p><a class="link-freccia" href="%s">%s</a></p></div></section>') % (
        anno, anno, titolo or ('Con il sostegno di' if it else 'With the support of'), corpo,
        collega(rel, 'sponsor.html' if it else 'en/sponsor.html'), 'I partner del festival' if it else 'Festival partners')


def b_sponsor_media(pag):
    it = pag['lingua'] == 'it'
    corpo = c_loghi(pag['rel'], pag['lingua'], ['media'], None, titoli=False, misura='compatti')
    return ('<section class="blocco blocco--chiaro sostegno"><div class="contenitore"><h2 class="titolo-piccolo">%s</h2>%s</div></section>' % (
        'Media partner' if it else 'Media partners', corpo)) if corpo else ''


def piede_partner(pag):
    """Piè di pagina: istituzioni e main sponsor dell'edizione corrente, su ogni pagina (in home c'è la fascia completa)."""
    if pag['rel'] in ('index.html', 'en/index.html'):
        return ''
    rel, lingua = pag['rel'], pag['lingua']
    voci = [s for _, vv in sponsor_di(['main', 'istituzionali'], SITO['edizione_corrente']['anno']) for s in vv]
    corpo = '<ul class="loghi loghi--piede">%s</ul>' % ''.join(logo_html(rel, s, lingua) for s in voci)
    return ('<div class="piede-partner"><div class="contenitore"><p class="piede-partner__titolo">%s</p>%s'
            '<a class="link-freccia" href="%s">%s</a></div></div>\n') % (
        'Con il sostegno di' if lingua == 'it' else 'With the support of', corpo,
        collega(rel, 'sponsor.html' if lingua == 'it' else 'en/sponsor.html'), 'Tutti i partner' if lingua == 'it' else 'All partners')


def b_cifre_sponsor(pag):
    """Perché sostenere il BAFF: numeri veri (edizioni, pubblico registrato, stampa)."""
    it = pag['lingua'] == 'it'
    sp = []
    for a in sorted(NUMERI_ED):
        for v in NUMERI_ED[a]['voci']:
            if v['t'].startswith('spettatori'):
                sp.append((int(v['n'].replace('.', '')), v['n'], a))
    massimo = max(sp)
    art = articoli()
    return c_cifre([
        (str(len(EDIZIONI)), 'edizioni dal 2003' if it else 'editions since 2003'),
        (massimo[1], ('spettatori nel %d, il dato più alto pubblicato' if it else 'audience in %d, the highest published figure') % massimo[2]),
        (str(len(art)), 'articoli nella rassegna stampa' if it else 'articles in the press review'),
        (str(len({v['testata'] for v in art})), 'testate che ne hanno scritto' if it else 'publications that covered it'),
    ])


def b_premi_scuole(pag):
    """Scuole: i premi Made in Italy Scuole di tutte le edizioni, in schede con l'anno."""
    lista = sorted([p for p in PREMI if 'scuol' in p['premio'].lower()], key=lambda p: -p['anno'])
    return '<ul class="premi__elenco premi__elenco--anni">%s</ul><p><a class="link-freccia" href="%s">%s</a></p>' % (
        ''.join(scheda_premio(p, pag['lingua'], con_anno=True) for p in lista), collega(pag['rel'], 'premi.html'),
        'Albo d’oro di tutte le edizioni' if pag['lingua'] == 'it' else 'Roll of honour')


INSERTI = {
    'apertura': b_apertura, 'numeri': b_numeri, 'citazioni': b_citazioni, 'locandine': b_locandine,
    'archivio-edizioni': b_archivio_edizioni, 'albo': b_albo, 'rassegna': b_rassegna,
    'ospiti-2026': b_ospiti_2026, 'notizie': b_notizie,
    'foto-sala': lambda p: b_foto(p, 'sala'), 'foto-musica': lambda p: b_foto(p, 'musica'),
    'foto-ventennale': lambda p: b_foto(p, 'ventennale'),
    'conteggio-articoli': lambda p: str(len(articoli())),
    'conteggio-testate': lambda p: str(len({v['testata'] for v in articoli()})),
    'conteggio-foto': lambda p: migliaia(conta_foto()),
    # componenti comuni (design-completo)
    'numeri-edizione': b_numeri_edizione, 'ospiti-edizione': b_ospiti_edizione, 'premi-edizione': b_premi_edizione,
    'albo-schede': b_albo_schede, 'premi-tutti': b_premi_tutti, 'spettatori': b_spettatori,
    'contributi-cifre': b_contributi_cifre, 'contributi-grafico': b_contributi_grafico, 'contributi-tabelle': b_contributi_tabelle,
    'cronologia': b_cronologia, 'consiglio': b_consiglio, 'staff': b_staff, 'giuria': b_giuria,
    'documenti-istituzionali': b_documenti_istituzionali, 'ospiti-storici': b_ospiti_storici,
    'sponsor-pagina': b_sponsor_pagina, 'sponsor-livelli': b_sponsor_livelli, 'sponsor-fascia': b_sponsor_fascia,
    'sponsor-anno': b_sponsor_anno, 'sponsor-programma': lambda p: b_sponsor_anno(p, ['main', 'partner', 'culturali']),
    'sponsor-biglietteria': lambda p: b_sponsor_anno(p, ['main', 'partner']),
    'sponsor-media': b_sponsor_media,
    'conteggio-premi': lambda p: str(len(PREMI)), 'cifre-sponsor': b_cifre_sponsor, 'premi-scuole': b_premi_scuole,
}


def etichette_tabelle(corpo):
    """Tabelle di dati (class="trasparenza-table"): ogni cella porta il nome della colonna,
    così sul telefono la riga si legge come una scheda (vedi sito.css)."""
    def tabella(m):
        t = m.group(0)
        nomi = [testo_semplice(x) for x in re.findall(r'<th[^>]*>(.*?)</th>', t, re.S)]
        def riga(r):
            i = [0]
            def cella(c):
                n = nomi[i[0]] if i[0] < len(nomi) else ''
                i[0] += 1
                return '<td data-etichetta="%s"' % esc(n)
            return re.sub(r'<td(?=[\s>])', cella, r.group(0))
        return re.sub(r'<tr[^>]*>.*?</tr>', riga, t, flags=re.S)
    return re.sub(r'<table[^>]*class="[^"]*trasparenza-table[^"]*"[^>]*>.*?</table>', tabella, corpo, flags=re.S)


def inserisci(pag, corpo):
    def sost(m):
        nome = m.group(1)
        if nome not in INSERTI:
            ERRORI.append('%s: inserto sconosciuto «%s»' % (pag['rel'], nome))
            return ''
        return INSERTI[nome](pag)
    return re.sub(r'<!-- @inserisci ([a-z0-9-]+) -->', sost, corpo)


# --------------------------------------------------------------------------
# Pagine edizione
# --------------------------------------------------------------------------

def elenchi_film(corpo):
    """Elenchi di film scritti come testo («<strong>Titolo</strong> (di Regista)<br>») -> griglia di schede."""
    def lista(m):
        voci = re.findall(r'<strong>(.*?)</strong>\s*\((?:di\s+)?(.*?)\)', m.group(1), re.S)
        if len(voci) < 3:
            return m.group(0)
        return '<ul class="film-elenco">%s</ul>' % ''.join(
            '<li><span class="film-elenco__titolo">%s</span><span class="film-elenco__regia">%s</span></li>' % (t.strip(), r.strip()) for t, r in voci)
    return re.sub(r'<p>((?:\s*<strong>[^<]*</strong>\s*\([^)]*\)\s*(?:<br>)?)+)\s*</p>', lista, corpo)


def pagina_edizione(pag):
    anno = int(pag['fm']['anno'])
    e = ED_PER_ANNO[anno]
    rel = pag['rel']
    corpo = pag['corpo']
    # 1. via il vecchio «page-hero» e la scheda introduttiva: li sostituisce la testata generata
    corpo = re.sub(r'\s*<section class="page-hero".*?</section>\n', '\n', corpo, count=1, flags=re.S)
    m = re.search(r'\s*<section class="page-section">\s*<div class="page-section__container">\s*<div class="archivio-intro">.*?</section>\n', corpo, re.S)
    sintesi = ''
    if m:
        dettagli = re.search(r'<div class="storia-entry__body".*?</div></div>', m.group(0), re.S)
        if dettagli:
            sintesi = dettagli.group(0)
        corpo = corpo[:m.start()] + '\n' + corpo[m.end():]
    # 2. il sottomenu dell'edizione resta; aggiunge «Cosa si è scritto» se ci sono articoli
    blocco_stampa = b_rassegna_anno(pag, anno)
    if blocco_stampa:
        corpo = corpo.replace('<a href="rassegna-stampa.html#anno-%d" class="festival-subnav__link">Rassegna stampa</a>' % anno,
                              '<a href="#stampa-%d" class="festival-subnav__link">Cosa si è scritto</a>' % anno)
    # 2b. il sottomenu diventa la griglia di salti della testata (al massimo 6: le prime 4 e le ultime 2)
    salti = ''
    m = re.search(r'\s*<nav class="festival-subnav".*?</nav>\n', corpo, re.S)
    if m:
        voci = re.findall(r'<a href="([^"]+)" class="festival-subnav__link">(.*?)</a>', m.group(0))
        if len(voci) > 6:
            voci = voci[:4] + voci[-2:]
        salti = salti_html([(e, h) for h, e in voci], 'it')
        corpo = corpo[:m.start()] + '\n' + corpo[m.end():]
    # 3. sezioni lunghe a fisarmonica: ogni <section> con titolo h2 diventa <details>
    def fisarmonica(m):
        sezione = m.group(0)
        if 'archivio-details' in sezione:
            sezione = re.sub(r'<details class="archivio-details"><summary>[^<]*</summary>', '', sezione, count=1)
            sezione = re.sub(r'</details>(\s*</div>\s*</section>)$', r'\1', sezione)
        sezione = re.sub(r'^<section class="page-section', '<section class="page-section page-section--fisa', sezione)
        sezione = re.sub(r'<h2 class="page-section__title"([^>]*)>(.*?)</h2>',
                         r'<details class="fisarmonica"><summary><h2 class="page-section__title"\1>\2</h2></summary><div class="fisarmonica__corpo">',
                         sezione, count=1, flags=re.S)
        sezione = re.sub(r'(\s*</div>\s*</section>)$', r'</div></details>\1', sezione)
        return sezione
    corpo = re.sub(r'<section class="page-section[^"]*" id="[^"]+">.*?\n    </section>', fisarmonica, corpo, flags=re.S)
    # la prima fisarmonica («L'edizione») resta aperta
    corpo = corpo.replace('<details class="fisarmonica">', '<details class="fisarmonica" open>', 1)
    # 4. testata generata
    c = e['copertina']
    if c and c['tipo'] == 'locandina':
        credito = (' di %s' % esc(e['locandina_credito'])) if e.get('locandina_credito') else ''
        figura = '<figure class="ed-testa__locandina">%s<figcaption>Locandina %d%s</figcaption></figure>' % (
            immagine(rel, c['file480'], None, c['alt'], 480, int(round(480 * c['altezza'] / c['larghezza'])) if c['file480'].endswith('-480.webp') else 1120, caricamento='eager', priorita=True), anno, credito)
    elif c:
        striscia = ' ed-testa__foto--striscia' if c['altezza'] / c['larghezza'] < 0.5 else ''
        figura = '<figure class="ed-testa__foto%s">%s<figcaption>BAFF %d</figcaption></figure>' % (striscia,
            immagine(rel, c['file'], c['file480'], c['alt'], c['larghezza'], c['altezza'], caricamento='eager', priorita=True,
                     sizes='(min-width: 1024px) 50vw, 100vw'), anno)
    else:
        figura = ''
    prec = ED_PER_ANNO.get(anno - 1)
    succ = ED_PER_ANNO.get(anno + 1)
    link = []
    if e.get('foto_galleria'):
        link.append(('Le %d foto del %d' % (e['foto_galleria'], anno), 'immagini.html#anno-%d' % anno))
    if any(v['edizione'] == anno for v in RASSEGNA):
        link.append(('Rassegna stampa %d' % anno, 'rassegna-stampa.html#anno-%d' % anno))
    if any(p['anno'] == anno for p in PREMI):
        link.append(('I premiati del %d' % anno, 'premi.html#anno-%d' % anno))
    else:
        link.append(('Albo d’oro', 'premi.html'))
    azioni = ''.join('<a class="pulsante%s" href="%s">%s</a>' % ('' if i == 0 else ' pulsante--chiaro', collega(rel, h), esc(t))
                     for i, (t, h) in enumerate(link))
    albo = ''
    if e.get('albo'):
        a = e['albo']
        albo = '<dl class="ed-testa__premi"><dt>Miglior film</dt><dd>%s</dd>%s</dl>' % (
            a['miglior_film'], '<dt>Premio Platinum Dino Ceccuzzi</dt><dd>%s</dd>' % esc(a['platinum']) if a['platinum'] else '')
    naviga = '<nav class="ed-naviga" aria-label="Altre edizioni">%s<a href="%s">Tutte le edizioni</a>%s</nav>' % (
        '<a href="%s" rel="prev">&larr; %d</a>' % (collega(rel, prec['pagina']), prec['anno']) if prec else '<span></span>',
        collega(rel, 'archivio.html'),
        '<a href="%s" rel="next">%d &rarr;</a>' % (collega(rel, succ['pagina']), succ['anno']) if succ else '<span></span>')
    testa = (
        '<section class="ed-testa">\n<div class="contenitore ed-testa__dentro">\n'
        '<nav class="briciole" aria-label="Percorso"><a href="%s">Home</a> / <a href="%s">Archivio</a> / <span aria-current="page">%d</span></nav>\n'
        '<div class="ed-testa__griglia">%s<div class="ed-testa__testo"><p class="occhiello">%s edizione</p>'
        '<h1 class="ed-testa__titolo">BAFF %d</h1><p class="ed-testa__date">%s</p>'
        '%s%s%s<div class="azioni">%s</div></div></div>\n%s'
        '</div>\n</section>\n') % (
        collega(rel, 'index.html'), collega(rel, 'archivio.html'), anno, figura, e['numero'], anno,
        esc(((e.get('date') + ' · ') if e.get('date') else '') + 'Busto Arsizio'),
        '' if sintesi else '<p class="ed-testa__riga">%s</p>' % esc(e.get('riga', '')),
        sintesi, albo, azioni, salti)
    corpo = elenchi_film(corpo)
    corpo = testa + corpo + '\n' + blocco_stampa + '\n' + b_sponsor_anno(pag) + '\n<div class="contenitore">%s</div>\n' % naviga
    return corpo


# --------------------------------------------------------------------------
# Controlli, sitemap, robots, indice della ricerca
# --------------------------------------------------------------------------

def testo_semplice(h):
    h = re.sub(r'<(script|style)[^>]*>.*?</\1>', ' ', h, flags=re.S)
    h = re.sub(r'<[^>]+>', ' ', h)
    return re.sub(r'\s+', ' ', html.unescape(h)).strip()


def controlla_collegamenti(generate):
    """Ogni collegamento locale (href, src, srcset) deve portare a un file esistente in _site/,
    e ogni ancora #id deve esistere nella pagina di arrivo."""
    rotti = []
    ids = {}
    for rel, contenuto in generate.items():
        ids[rel] = set(re.findall(r'\sid="([^"]+)"', contenuto))
    for rel, contenuto in generate.items():
        cartella = os.path.dirname(rel)
        attr = re.findall(r'\s(?:href|src)="([^"]+)"', contenuto)
        for s in re.findall(r'\ssrcset="([^"]+)"', contenuto):
            attr += [x.strip().split(' ')[0] for x in s.split(',')]
        for a in attr:
            a = html.unescape(a)
            if assoluto(a) and not a.startswith('#'):
                continue
            percorso, _, ancora = a.partition('#')
            percorso = percorso.split('?')[0]
            if percorso.startswith('/'):
                dest = percorso.lstrip('/')
            elif percorso == '':
                dest = rel
            else:
                dest = os.path.normpath(os.path.join(cartella, percorso)).replace(os.sep, '/')
            if dest == '' or dest == '.':
                dest = 'index.html'
            if not os.path.exists(os.path.join(USCITA, dest)):
                rotti.append('%s -> %s' % (rel, a))
                continue
            if ancora and dest.endswith('.html') and dest in ids and ancora not in ids[dest]:
                rotti.append('%s -> %s (ancora mancante)' % (rel, a))
    return rotti


def scrivi_sitemap(generate, esistenti):
    righe = ['<?xml version="1.0" encoding="UTF-8"?>',
             '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
    for rel in sorted(generate):
        if 'noindex' in generate[rel][:3000]:
            continue
        u = SITO['dominio'] + ('/' if rel == 'index.html' else '/' + rel)
        righe.append('  <url>\n    <loc>%s</loc>\n    <lastmod>%s</lastmod>' % (u, OGGI.isoformat()))
        altra = corrispondente(rel, esistenti)
        if altra:
            it, en = (rel, altra) if not rel.startswith('en/') else (altra, rel)
            righe.append('    <xhtml:link rel="alternate" hreflang="it" href="%s"/>' % (SITO['dominio'] + ('/' if it == 'index.html' else '/' + it)))
            righe.append('    <xhtml:link rel="alternate" hreflang="en" href="%s"/>' % (SITO['dominio'] + '/' + en))
        prio = '1.0' if rel in ('index.html',) else ('0.8' if rel.count('/') == 0 else '0.5')
        righe.append('    <priority>%s</priority>\n  </url>' % prio)
    righe.append('</urlset>')
    with open(os.path.join(USCITA, 'sitemap.xml'), 'w', encoding='utf-8') as f:
        f.write('\n'.join(righe) + '\n')
    with open(os.path.join(USCITA, 'robots.txt'), 'w', encoding='utf-8') as f:
        f.write('# baff.it - file generato da genera.py\n'
                '# I PDF della rassegna stampa hanno X-Robots-Tag: noindex (vercel.json)\n'
                'User-agent: *\nAllow: /\n\nSitemap: %s/sitemap.xml\n' % SITO['dominio'])


def scrivi_indice_ricerca(generate):
    voci = []
    for rel, contenuto in sorted(generate.items()):
        if rel in FUORI_RICERCA:
            continue
        m = re.search(r'<title>(.*?)</title>', contenuto)
        titolo = html.unescape(m.group(1)).split(' — ')[0].split(' - B.A.')[0] if m else rel
        corpo = contenuto[contenuto.find('<main'):contenuto.find('</main>')]
        titoli = ' '.join(testo_semplice(x) for x in re.findall(r'<h[1-3][^>]*>(.*?)</h[1-3]>', corpo, re.S))
        testo = testo_semplice(corpo)
        voci.append({'t': titolo, 'u': rel, 'l': 'en' if rel.startswith('en/') else 'it',
                     's': 'English' if rel.startswith('en/') else ('Edizioni' if rel.startswith('edizione-') else 'BAFF'),
                     'b': (titoli + ' ' + testo)[:6000]})
    js = 'window.BAFF_INDICE=' + json.dumps(voci, ensure_ascii=False, separators=(',', ':')) + ';\n'
    with open(os.path.join(USCITA, 'js', 'indice-ricerca.js'), 'w', encoding='utf-8') as f:
        f.write(js)
    return hashlib.sha1(js.encode('utf-8')).hexdigest()[:8]


def copia_statici():
    if os.path.exists(USCITA):
        shutil.rmtree(USCITA)
    os.makedirs(USCITA)
    for voce in STATICI:
        src = os.path.join(RADICE, voce)
        dst = os.path.join(USCITA, voce)
        if os.path.isdir(src):
            shutil.copytree(src, dst, ignore=shutil.ignore_patterns(*ESCLUSI), copy_function=collega_o_copia)
        elif os.path.exists(src):
            collega_o_copia(src, dst)


def collega_o_copia(src, dst):
    """Collegamento fisico quando si può (veloce, nessuno spazio in più), altrimenti copia."""
    try:
        os.link(src, dst)
    except OSError:
        shutil.copy2(src, dst)


def costruisci():
    copia_statici()
    elenco = tutte_le_pagine()
    esistenti = set(elenco)
    pagine = [leggi_pagina(r) for r in elenco]
    # prima passata: corpo delle pagine (serve per l'indice della ricerca)
    corpi = {}
    for p in pagine:
        corpo = p['corpo']
        if p['fm'].get('modello') == 'edizione':
            corpo = pagina_edizione(p)
        elif p['fm'].get('testa_titolo'):
            corpo = testa_pagina(p) + corpo
        corpi[p['rel']] = etichette_tabelle(inserisci(p, corpo))
    bozza = {p['rel']: '<title>%s</title><main>%s</main>' % (esc(p['fm'].get('titolo', '')), corpi[p['rel']]) for p in pagine}
    INDICE_VERSIONE[0] = scrivi_indice_ricerca(bozza)
    generate = {}
    for p in pagine:
        out = impagina(p, corpi[p['rel']], esistenti)
        dest = os.path.join(USCITA, p['rel'])
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        with open(dest, 'w', encoding='utf-8') as f:
            f.write(out)
        generate[p['rel']] = out
    scrivi_sitemap(generate, esistenti)
    rotti = controlla_collegamenti(generate)
    print('Pagine generate: %d (modalità home: %s)' % (len(generate), modalita()))
    if ERRORI:
        print('\n'.join(ERRORI))
    if rotti:
        print('Collegamenti locali rotti: %d' % len(rotti))
        for r in rotti[:80]:
            print('  ' + r)
        return 1
    print('Collegamenti locali rotti: 0')
    return 1 if ERRORI else 0


if __name__ == '__main__':
    esito = costruisci()
    if '--servi' in sys.argv and esito == 0:
        import http.server
        import functools
        gestore = functools.partial(http.server.SimpleHTTPRequestHandler, directory=USCITA)
        print('http://127.0.0.1:8080/')
        http.server.ThreadingHTTPServer(('127.0.0.1', 8080), gestore).serve_forever()
    sys.exit(esito)
