# baff.it — come è fatto il sito (registro delle decisioni)

Sito del B.A. Film Festival di Busto Arsizio. Pubblicato su Vercel dal ramo
`claude/web-dev-discussion-tAFwR`. Questo file non va online (`.vercelignore`).

## Regola principale
Il sito è **generato**. Si corregge alla sorgente e si rigenera; `_site/` non si tocca mai
a mano (è fuori da git e Vercel lo ricostruisce a ogni pubblicazione).

    python3 genera.py            # costruisce _site/ e controlla i collegamenti
    python3 genera.py --servi    # costruisce e serve su http://127.0.0.1:8080

## Dove stanno le cose
- `sorgente/pagine/` — il contenuto di ogni pagina, **stesso percorso dell'URL**
  (`programma.html`, `en/programma.html`, `film/accattone.html`). In testa un blocco
  `---` con `titolo`, `descrizione`, `immagine`, `css`, `js`, eventuale `modello: edizione`.
  Blocchi opzionali `<!-- @testa -->` (JSON-LD, stili) e `<!-- @script -->`.
- `sorgente/dati/` — `sito.json` (edizione corrente, prossima, contatti), `menu.json`
  (menu a 6 voci e piè di pagina, it/en), `edizioni.json` (anno, numero, date, riga,
  copertina, albo d'oro), `rassegna.json` (458 voci), `citazioni.json` («Dicono di noi»), `premi.json`,
  `numeri-edizioni.json`, `contributi.json`, `sponsor.json`, `storia.json`, `persone.json`.
- `genera.py` — intestazione, menu, piè di pagina, `<head>` (canonical, hreflang, Open
  Graph, JSON-LD in home), banner cookie, ricerca, sitemap.xml, robots.txt, indice della
  ricerca (`js/indice-ricerca.js`), pagine edizione, archivio, rassegna, home.
- Blocchi generati dai dati: nelle pagine si scrive `<!-- @inserisci nome -->`
  (apertura, numeri, citazioni, locandine, archivio-edizioni, albo, rassegna, ospiti-2026,
  foto-sala, foto-musica, foto-ventennale, conteggio-articoli/testate/foto, e i componenti comuni descritti sotto).
- `css/sito.css` — sistema grafico (dopo `style.css`, che resta per i contenuti vecchi).
- `strumenti/immagini.py` — versioni WebP leggere (serve Pillow, si lancia a mano; i file
  prodotti si salvano in git).

## Decisioni e ragioni
- **Generatore in Python (solo libreria standard), non Eleventy.** Eleventy era la scelta
  consigliata, ma nel lavoro del 4/12/2026 non è stato possibile eseguire Node in locale, e
  senza poter provare la costruzione non si cambia il modo in cui il sito va online. Lo
  schema è lo stesso di Eleventy (modelli, dati JSON, permalink uguali agli URL): il
  passaggio a Eleventy, se servirà, è meccanico. Su Vercel: `buildCommand python3 genera.py`,
  `outputDirectory _site` (vedi `vercel.json`).
- **URL invariati**: ogni pagina esce con lo stesso nome di prima (`*.html`, `en/...`).
  Niente `cleanUrls`. I reindirizzamenti della fase 1 restano in `vercel.json`.
- **La costruzione fallisce** se c'è un collegamento locale rotto o un'ancora mancante:
  così un errore non va online.
- **Modalità della home** (prima / durante / dopo il festival): calcolata alla costruzione
  dalle date in `sito.json`. Cambiando le date si cambia la home; serve una nuova
  pubblicazione perché la modalità cambi.
- **Menu a 6 voci uguale su telefono e computer**: Programma, Film, Biglietti (pulsante),
  Archivio, Vieni al festival, Stampa e sponsor. Il resto nel piè di pagina.
- **Colori** dalla locandina XXIV di Paolo Bacilieri: blu notte `#132c49`, giallo `#f5df32`,
  un solo rosso `#c8102e` (5,9:1 su bianco). Su fondo blu il testo è bianco o giallo, mai
  rosso. Testo secondario `#4a5563` (7,6:1). Caratteri in locale: Montserrat (titoli) e
  DM Sans (testo); Bebas Neue tolto.
- **Niente emoji come icone**: le vecchie icone delle schede storia/edizione sono
  diventate segni grafici in CSS (`storia-entry__icon--premio` ecc.).
- **Archivio**: locandina quando c'è (2006, 2016-2019, 2021, 2023-2026: elenco e fonti in LOCANDINE.md del coordinatore), altrimenti una foto dell'anno
  (`edizioni.json` → `copertina.tipo`). Albo d'oro solo con dati delle pagine edizione.
- **Rassegna stampa**: dati in `rassegna.json`; i PDF restano in `docs/rassegna-stampa/`
  con `X-Robots-Tag: noindex` (vercel.json). `REGISTRO.csv` non viene pubblicato.
- **Notizie** (`news.html`, `en/news.html`): ricostruita l'8/12/2026. Solo notizie con fonte (vecchio sito, rassegna stampa,
  articoli di testata), dati in `sorgente/dati/notizie.json`, inserto `<!-- @inserisci notizie -->`, filtro per anno
  (`js/notizie.js`). Le notizie non confermate sono state tolte (testo originale in `DA-VERIFICARE-ORGANIZZAZIONE.md`).
  Per aggiungere una notizia: una voce nel JSON con fonte (e `url` se è un articolo online); mai fatti non verificati.
- **Negozio**: non esiste più. `shop.html` conteneva solo biglietti e ora reindirizza a `biglietteria.html` (vercel.json).
- Dove manca un dato si scrive «in arrivo» e si annota in `DA-VERIFICARE-ORGANIZZAZIONE.md`.

- **Rifinitura geometrica (dicembre 2026, ramo `rifinitura-mobile`)**, in fondo a `css/sito.css`:
  margine laterale 20/32/48 px, colonne 4/8/12 con spazio 16/24; spazi 8/16/24/32/48/64 (96 solo da
  computer); angoli vivi ovunque (la locandina è squadrata) e niente ombre; un solo bordo da 2 px, fasce
  colorate da 8 px; immagini 16:9 (foto di testata e di sezione), 2:3 (locandine e ritratti), 4:3
  (gallerie); pulsanti alti 48 px; icone 24 px; tutto allineato a sinistra; niente comparse a scorrimento.
- **Testi lunghi sul telefono**: `js/leggi.js` (su tutte le pagine) mostra al massimo circa 60 parole di
  seguito e mette il resto dietro «Leggi tutto»; il testo resta intero nella pagina. Gli estratti della
  rassegna stanno su 3 righe. In home 3 citazioni in vista, le altre dietro «Altre citazioni».
  I testi introduttivi si scrivono brevi alla sorgente.

- **Allineamento delle pagine (dicembre 2026, ramo `allineamento-pagine`)**: una sola testata per tutte le pagine
  interne, scritta da `genera.py` (`testa_pagina`) a partire dai campi in testa alla pagina:
  `testa_titolo`, `testa_sotto`, `testa_occhiello`, `testa_breve` (voce corta nel percorso),
  `briciole: Home > index.html | Ospiti > ospiti.html | Abel Ferrara` (se manca la voce di menu la aggiunge da sé),
  `salti: Le sezioni > #sezioni | Masterclass > #masterclass` (griglia di rettangoli nella testata; niente più sottomenu
  a strisce). Nelle edizioni i salti sono al massimo 6. **Non scrivere più testate a mano nelle pagine.**
  I componenti vecchi di `style.css` (schede, etichette, pulsanti, note, filtri, tabelle, loghi) sono riportati sui
  mattoni comuni nel blocco «ALLINEAMENTO DELLE PAGINE» in fondo a `css/sito.css`; nelle pagine nuove usare
  direttamente `.contenitore`, `.blocco`, `.titolo-sezione`, `.occhiello`, `.scheda-info`, `.pulsante`, `.link-freccia`.
  Tabelle di dati con `class="trasparenza-table"`: `genera.py` scrive il nome della colonna su ogni cella e sul
  telefono ogni riga diventa una scheda. Niente colori in linea: solo blu notte, giallo, rosso, carta e grigi del testo.
  Inventario e motivi pagina per pagina: `baff-revisione/INVENTARIO-PAGINE.md` (cartella del coordinatore).

- **Design completo (dicembre 2026, ramo `design-completo`)**: tutta la pagina conta, sezione per sezione fino al piè.
  **Regola: ogni dato ripetuto o numerico va in un componente, mai in un paragrafo.** Premi, giurie, numeri, contributi,
  ospiti, sponsor e documenti stanno in `sorgente/dati/` e si mostrano con i componenti comuni di `genera.py` (funzioni
  `c_*`, stili nel blocco «COMPONENTI COMUNI» in fondo a `css/sito.css`):
  - `c_cifre` — riquadri con cifra grande ed etichetta (`.numeri`); inserti `numeri`, `numeri-edizione`, `cifre-sponsor`, `contributi-cifre`;
  - `c_barre` / `c_ripartizione` — grafici in HTML/CSS generati dai dati (barre per anno; barre a segmenti per voce), con
    titolo, nota sulla fonte e **tabella dei dati sotto** (`<details>`); niente librerie. Inserti `spettatori`, `contributi-grafico`;
  - `c_premi` — premi di un anno: miglior film e premio alla carriera in evidenza (blu), poi schede per categoria;
    dati `premi.json` (anno, categoria, premio, vincitore, evidenza, motivazione). Inserti `premi-edizione`,
    `albo-schede` (una scheda per anno), `premi-tutti` (pagina `premi.html` con grafico, filtri per anno/categoria/testo, `js/premi.js`);
  - `c_persone` — persone con ritratto 2:3 o, se manca, le iniziali; dati `persone.json` (consiglio, staff, ringraziamenti,
    giuria). Inserti `consiglio`, `staff`, `giuria`, `ospiti-edizione`, `ospiti-storici`;
  - `c_documenti` — documenti con tipo, data, peso letto dal file e pulsante «Scarica» (`documenti-istituzionali`);
  - `c_domande` — domande frequenti a fisarmonica (`.domande`, `<details>`);
  - `c_loghi` — loghi in celle 3:2, **stessa altezza ottica** (area uguale: larghezza = 50% × radice del rapporto),
    in scala di grigi con il colore al passaggio del mouse (sul telefono sempre a colori): così marchi di colori diversi
    non litigano con la tavolozza della locandina. Dati `sponsor.json` (livelli, nome, logo, livello, anni, url).
    Inserti `sponsor-pagina`, `sponsor-livelli`, `sponsor-fascia` (home), `sponsor-anno` (edizioni: «Con il sostegno di»),
    `sponsor-programma`, `sponsor-biglietteria`, `sponsor-media` (rassegna e area stampa); il piè di ogni pagina
    (tranne la home) mostra istituzioni e main sponsor dell'edizione corrente (`piede_partner`);
  - `c_cronologia` — cronologia delle edizioni (`storia.json` + `edizioni.json` + spettatori), inserto `cronologia`.
  Le pagine edizione non hanno più numeri, ospiti e premi scritti a mano: `numeri-edizioni.json` e `premi.json`, e gli elenchi
  di film «<strong>Titolo</strong> (di Regista)» diventano schede (`elenchi_film`). Contributi pubblici: `contributi.json`.
  Dati mancanti: non si disegnano; si annotano in `DA-VERIFICARE-ORGANIZZAZIONE.md` (punti 38-45).

## Prove prima di pubblicare
`python3 genera.py` (0 collegamenti rotti) e la sweep con Playwright a 390/768/1440 px
(errori JS, sforamenti, bersagli ≥ 44 px, contrasti AA). Gli script di prova usati nella
fase 2 sono nella cartella di lavoro del coordinatore (`baff-lavoro/fase2/prove.py`).
