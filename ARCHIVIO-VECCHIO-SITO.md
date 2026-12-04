# Archivio del vecchio sito baff.it → nuovo sito

Ramo di lavoro: `archivio-vecchio-sito` (partito da `claude/web-dev-discussion-tAFwR`, commit cc8edce).
Fonte: copia del vecchio WordPress fatta il 4/12/2026 (162 pagine, 3 articoli, 4.131 file multimediali, 1,2 GB di originali)
e ordine originale delle gallerie 2015-2024 (`baff-ordine.json`).

## Cosa è cambiato nel nuovo sito

| Pagina | Cosa |
|---|---|
| `immagini.html` | Rifatta: 1.900 foto 2015-2024 (prima 93 collegate al vecchio sito, che non esiste più), nell'ordine originale, divise per giornata con i titoli del vecchio sito; filtri per anno (si apre sul 2024, c'è «Tutti»); didascalie (nomi di ospiti e attori, credito del fotografo) prese dal vecchio sito; visualizzatore con foto grande; indirizzo diretto per anno `immagini.html#anno-2019`. |
| `edizione-2003.html` … `edizione-2021.html` | **19 pagine nuove**, stesso modello di edizione-2022…2025 (testata, sottomenu, sezioni): testo dell'edizione (numeri, ospiti, premiati, film), le pagine collegate del vecchio sito (programma, premiati, film, scuole, corti, libreria, masterclass, omaggi, ospiti speciali…), locandine e punti salienti presi da `storia.html`, 12 foto della galleria e pulsante «Tutte le N foto». Le sezioni lunghe (programmi, schede film) sono chiuse in «Mostra…». |
| `edizione-2022.html` … `edizione-2025.html` | **Rifatte** con lo stesso modello e i contenuti completi del vecchio sito (vedi «Contraddizioni», punto 1). Le schede ospite del nuovo sito (Nada, Ghini, Bille August, Bellocchio, Skolimowski, Bonello, Nichetti) sono state tenute, spostate all'anno giusto. |
| `archivio.html` | **Nuova**: schede di tutte le edizioni 2003-2025 (locandina, date, un punto saliente, numero di foto) + tre pagine generali del vecchio sito (Made in Italy, Giornate del cinema di animazione, Volontari). |
| `storia.html`, `festival.html` | Locandine ora locali; in ogni anno della timeline il pulsante «Scopri l'edizione AAAA». |
| `index.html` | Le schede «edizioni» della home portano alla pagina dell'edizione (prima tutte a festival.html); immagini locali; la scheda «Enrico Vanzina» portava a una pagina inesistente, ora va a `edizione-2019.html#enrico-vanzina`. |
| `comunicati.html` | Archivio comunicati: 3 comunicati stampa PDF del BAFF 2015 (in `documenti/comunicati/`) + i comunicati in pagina (12/10/2015 Festa del Cinema di Roma, 6/3/2020 rinvio XVIII edizione); per ogni anno il collegamento all'edizione. |
| `news.html`, `selezione.html`, `film/*.html`, `en/*.html` | Tutti i collegamenti a `www.baff.it/wp-content/…` sostituiti con file locali. |
| menu mobile e piè di pagina (tutte le pagine IT, film/ e en/) | Aggiunta la voce «Archivio edizioni» (in inglese «Archive (in Italian)») accanto a «Immagini». |
| `en/index.html`, `en/news.html`, `en/ospiti.html`, `en/giuria.html` | Corretti collegamenti già rotti (immagini, comunicati, stampa, istituzionale, note legali puntavano a file inesistenti in `en/`): ora alle pagine italiane. |
| `css/archivio.css`, `js/archivio.js`, `js/gallery.js` | Componenti aggiunti (gallerie per giornata, schede archivio, visualizzatore foto). `gallery.js` ampliato (anni, sezioni, didascalie, indirizzo per anno), usato solo da immagini.html. |

## Versione inglese
Non tradotta. Aggiunti solo: voce «Archive (in Italian)» nel piè di pagina e nel menu mobile delle pagine `en/`
(porta a `archivio.html`) e i collegamenti corretti verso le pagine italiane elencati sopra.
Il pulsante «EN» delle pagine d'archivio porta a `en/index.html`.

## Foto nel sito per anno (galleria Immagini)

| Anno | Foto | Giornate/sezioni |
|---|---|---|
| 2015 | 185 | 11 |
| 2016 | 279 | 10 |
| 2017 | 216 | 11 |
| 2018 | 227 | 9 |
| 2019 | 156 | 10 |
| 2020 | 36 | 6 |
| 2021 | 108 | 8 |
| 2022 | 192 | 8 |
| 2023 | 300 | 9 |
| 2024 | 201 | 9 |
| **Totale** | **1900** | |

2025: il vecchio sito non aveva una galleria 2025. 2023 e 2024: il vecchio sito non aveva didascalie per foto,
si usa il titolo della giornata.

Foto dell'ordine originale non disponibili tra gli originali scaricati (download fallito il 4/12, vedi `_errori-media.txt`):
- 2021, «12 Novembre 2021»: `2021/11/Made-in-Italy-Anteprime-“Take-Away”-di-Renzo-Carbonera-12.jpg`
- 2018, «6 Maggio 2018»: `2018/05/giogara292891-Realtà-Virtuale-e-Aumentata-a-cura-di-ImmersiO.jpg`
- 2018, «6 Maggio 2018»: `2018/05/giogara292927-Realtà-Virtuale-e-Aumentata-a-cura-di-ImmersiO.jpg`
- 2018, «6 Maggio 2018»: `2018/05/giogara295533-Realtà-Virtuale-e-Aumentata-a-cura-di-ImmersiO.jpg`
- 2018, «6 Maggio 2018»: `2018/05/giogara295508-Realtà-Virtuale-e-Aumentata-a-cura-di-ImmersiO.jpg`
- 2018, «6 Maggio 2018»: `2018/05/giogara295611-Realtà-Virtuale-e-Aumentata-a-cura-di-ImmersiO.jpg`
- 2016, «18 Marzo 2016»: `2016/03/GiovanniGaravaglia-0216Baff-2016-Day-7A-talo-dì-talo-Fabio-Gallazzi-Umberto-Rosanna-Giampiero-Rosanna-Gigi-farioli-andrea-Castellanza.jpg`
- 2016, «18 Marzo 2016»: `2016/03/GiovanniGaravaglia-0238Baff-2016-Day-7A-talo-dì-talo-Fabio-Gallazzi-Umberto-Rosanna-Giampiero-Rosanna-Gigi-farioli-andrea-Castellanza.jpg`
- 2016, «18 Marzo 2016»: `2016/03/GiovanniGaravaglia-0305Baff-2016-Day-7a-talò-dì-talo-gigi-Farioli-eugenio-vignati-paola-reguzzoni-alessandro-munari-emanuele-antonelli-steve-della-casa.jpg`
- 2016, «17 Marzo 2016»: `2015/03/GiovanniGaravaglia-0062Baff-2016Caffè-Letterario-sabrina-Paravicini-Angelo-Caruso-Andrea-Castellanza.jpg`
- 2016, «17 Marzo 2016»: `2015/03/GiovanniGaravaglia-0072Baff-2016Caffè-Letterario-sabrina-Paravicini-Angelo-Caruso-rita-Bugliosi.jpg`

## Immagini per il web
- Originali mai nel repo. WebP: grande max 1600 px lato lungo (qualità 78), miniatura 480 px (qualità 72); metadati EXIF/GPS tolti.
- Percorsi `images/archivio/AAAA/MM/nome.webp` (stessa cartella del vecchio `uploads/AAAA/MM`), nomi senza accenti.
- Peso aggiunto: circa 214 MB di immagini (4.482 file, nessuno sopra 2 MB) + 1,5 MB di PDF comunicati. Budget 400 MB rispettato.

## Comunicati stampa messi nel sito (PDF prodotti dal BAFF, carta intestata B.A. Film Factory)
- `documenti/comunicati/2015-03-26-cs-baff-conferenza-stampa.pdf` (vecchio `2015/04/CS-Baff-26-marzo-2015ok.pdf`)
- `documenti/comunicati/2015-cs-omaggio-a-mario-monicelli.pdf` (vecchio `2015/03/CS-Omaggio-a-Mario-Monicelli.pdf`)
- `documenti/comunicati/2015-04-18-cs-programma.pdf` (vecchio `2015/04/CS-programma-Baff-18-aprile.pdf`)

Non messi: `Cs-MIBArt*.pdf` 2017 (programma del MIBArt, non è chiaro che sia del BAFF), tutti i PDF di giornali e
rassegna stampa, programmi e regolamenti PDF (documenti, non comunicati), lo zip del logo.

## Mappatura pagina per pagina (162 pagine del vecchio sito)

| Slug vecchio | Titolo | Dove va nel nuovo sito |
|---|---|---|
| altre-sedi-del-festival | Altre sedi del festival | non portato: luoghi.html nuova (i link vecchi portano lì) |
| animazione | Le giornate del cinema di animazione | archivio.html (sezione) |
| anteprime | Anteprime | edizione-2023.html (sezione «Anteprime») |
| anteprime-baff-2019 | Anteprime baff 2019 | edizione-2019.html (sezione «Anteprime baff») |
| b-a-film-factory | B.A. Film Factory | non portato: chi siamo / istituzionale del nuovo sito (più recente) |
| ba-film-festival-e-rai-cinema-channel-contest-per-corti-in-realta-virtuale | BA Film Festival e Rai Cinema Channel contest per corti in realtà virtuale | edizione-2019.html (sezione «Contest corti in realtà virtuale con Rai Cinema Channel») |
| baff-con-france-odeon | Baff con France Odeon | edizione-2019.html (sezione «BAFF con France Odeon») |
| baff-in-corto-2019 | Baff in corto 2019 | edizione-2019.html (sezione «BAFF in corto») |
| baff-in-corto-2020 | Baff in corto 2020 | edizione-2020.html (sezione «BAFF in corto») |
| baff-in-corto-2021 | Baff in corto 2021 | edizione-2021.html (sezione «BAFF in corto») |
| baff-in-corto-2022 | Baff in corto 2022 | edizione-2022.html (sezione «BAFF in corto») |
| baff-in-corto-2023 | Baff in corto 2023 | edizione-2023.html (sezione «BAFF in corto») |
| baff-in-corto-2024 | Baff in corto 2024 | edizione-2024.html (sezione «BAFF in corto») |
| baff-in-libreria | BAFF in libreria | edizione-2019.html (sezione «BAFF in libreria») |
| baff-in-libreria-2022 | Baff in libreria 2022 | edizione-2022.html (sezione «BAFF in libreria») |
| baff-in-libreria-2023 | Baff in libreria 2023 | edizione-2023.html (sezione «BAFF in libreria») |
| baff-in-libreria-2024 | Baff in libreria 2024 | edizione-2024.html (sezione «BAFF in libreria») |
| baff-in-serie-2024 | Baff in serie 2024 | edizione-2024.html (sezione «BAFF in serie») |
| baff-off | Baff off | edizione-2016.html (sezione «BAFF off») |
| baff-short-cuts | Baff short cuts 2017 | edizione-2017.html (sezione «Baff Short Cuts») |
| baff-short-cuts-2018 | Baff short cuts 2018 | edizione-2018.html (sezione «Baff Short Cuts») |
| bertrand-bonello | Bertrand Bonello | edizione-2024.html (sezione «Bertrand Bonello») |
| bille-august | Bille August | edizione-2022.html (sezione «Bille August») |
| blog | Blog | escluso: vuota |
| carta-bianca-a-elisabetta-sgarbi | Carta bianca a Elisabetta Sgarbi | edizione-2016.html (sezione «Carta bianca a Elisabetta Sgarbi») |
| catalogo-2015 | Catalogo 2015 | escluso: solo un catalogo Issuu incorporato (servizio esterno) |
| cinema-estivo-2020 | Cinema estivo 2020 | edizione-2020.html (sezione «Cinema estivo») |
| comunicati-stampa | Comunicati stampa | vuota sul vecchio sito; comunicati.html arricchita con i comunicati del BAFF |
| comunicato-6-marzo-2020 | Comunicato 6 marzo 2020 | edizione-2020.html (sezione «Comunicato del 6 marzo 2020») |
| concorso-baffinvetrina | Concorso #baffinvetrina | edizione-2017.html (sezione «Concorso #baffinvetrina») |
| concorso-le-parti-in-commedia | Concorso le parti in commedia | edizione-2015.html (sezione «Concorso «Le parti in commedia»») |
| contatti | CONTATTI | non portato: contatti.html del nuovo sito è più recente |
| contest-visioni-future-2024 | Contest Visioni Future 2024 | edizione-2024.html (sezione «Contest Visioni Future») |
| documentari-istituto-antonioni | Documentari Istituto Antonioni | edizione-2019.html (sezione «Documentari dell’Istituto Antonioni») |
| edizione-2003 | Edizione 2003 | edizione-2003.html |
| edizione-2004 | Edizione 2004 | edizione-2004.html |
| edizione-2005 | Edizione 2005 | edizione-2005.html |
| edizione-2006 | Edizione 2006 | edizione-2006.html |
| edizione-2007 | Edizione 2007 | edizione-2007.html |
| edizione-2008 | Edizione 2008 | edizione-2008.html |
| edizione-2009 | Edizione 2009 | edizione-2009.html |
| edizione-2010 | Edizione 2010 | edizione-2010.html |
| edizione-2011 | Edizione 2011 | edizione-2011.html |
| edizione-2012 | Edizione 2012 | edizione-2012.html |
| edizione-2013 | Edizione 2013 | edizione-2013.html |
| edizione-2014 | Edizione 2014 | edizione-2014.html |
| edizione-2015 | Edizione 2015 | edizione-2015.html |
| edizione-2016 | Edizione 2016 | edizione-2016.html |
| edizione-2017 | Edizione 2017 | edizione-2017.html |
| edizione-2018 | Edizione 2018 | edizione-2018.html |
| edizione-2019 | Edizione 2019 | edizione-2019.html |
| edizione-2020 | Edizione 2020 | edizione-2020.html |
| edizione-2021 | Edizione 2021 | edizione-2021.html |
| edizione-2022 | Edizione 2022 | edizione-2022.html |
| edizione-2023 | Edizione 2023 | edizione-2023.html |
| edizione-2025-2 | Edizione 2025 | escluso: conteneva solo l’immagine del comunicato 2025, che non è tra gli originali scaricati il 4/12 |
| effetto-cinema | Effetto cinema | edizione-2018.html (sezione «Effetto cinema») |
| effetto-cinema-2023 | Effetto cinema 2023 | edizione-2023.html (sezione «Effetto cinema») |
| enrico-vanzina | Enrico Vanzina | edizione-2019.html (sezione «Enrico Vanzina») |
| expo-2015 | B. A. Film Festival e Expo 2015 | edizione-2015.html (sezione «Il BAFF e Expo 2015») |
| festival | FESTIVAL | non portato: stesso testo di festival.html nuova |
| fotografa-il-baff2015 | Fotografa il #Baff2015 | edizione-2015.html (sezione «Fotografa il #Baff») |
| fotografa-il-baff2016 | Fotografa il #Baff2016 | edizione-2016.html (sezione «Fotografa il #Baff») |
| fotografa-il-baff2017 | Fotografa il #Baff2017 | edizione-2017.html (sezione «Fotografa il #Baff») |
| gli-eroi-della-carta-stampata | Gli eroi della carta stampata | edizione-2017.html (sezione «Gli eroi della carta stampata») |
| home | HOME | escluso: vecchia home (contenuti 2024 già nelle edizioni) |
| home-blog | home blog | escluso: pagina di prova |
| home-prova | home prova | escluso: pagina di prova |
| i-film-del-2015 | I film del 2015 | edizione-2015.html (sezione «I film») |
| i-film-del-2016 | I film del 2016 | edizione-2016.html (sezione «I film») |
| i-film-del-2017 | I film del 2017 | edizione-2017.html (sezione «I film») |
| i-film-del-2018 | I premiati del 2018 | edizione-2018.html (sezione «I premiati») |
| i-film-del-2019 | I film del 2019 | edizione-2019.html (sezione «I film») |
| i-film-del-2022 | I film del 2022 | edizione-2022.html (sezione «I film») |
| i-film-del-2023 | I film del 2023 | edizione-2023.html (sezione «I film») |
| i-film-del-2024 | I film del 2024 | edizione-2024.html (sezione «I film») |
| i-premiati-2015 | I premiati 2015 | edizione-2015.html (sezione «I premiati») |
| i-premiati-2016 | I premiati 2016 | edizione-2016.html (sezione «I premiati») |
| i-premiati-2017 | I premiati 2017 | edizione-2017.html (sezione «I premiati») |
| i-premiati-del-2019 | I premiati del 2019 | edizione-2019.html (sezione «I premiati») |
| i-premiati-del-2023 | I premiati del 2023 | edizione-2023.html (sezione «I premiati») |
| i-premiati-del-2024 | I premiati del 2024 | edizione-2024.html (sezione «I premiati») |
| il-baff-alla-festa-del-cinema-di-roma | Il Baff alla Festa del Cinema di Roma | edizione-2015.html (sezione «Il BAFF alla Festa del Cinema di Roma») |
| il-cinema-a-busto-arsizio | Il cinema a Busto Arsizio | non portato: stesso testo di festival.html nuova |
| immagini | IMMAGINI | immagini.html (era la galleria 2023, già compresa nel filtro 2023) |
| immagini-2015 | Immagini 2015 | immagini.html, filtro 2015 (gallerie per giornata) |
| immagini-2016 | Immagini 2016 | immagini.html, filtro 2016 (gallerie per giornata) |
| immagini-2017 | Immagini 2017 | immagini.html, filtro 2017 (gallerie per giornata) |
| immagini-2018 | Immagini 2018 | immagini.html, filtro 2018 (gallerie per giornata) |
| immagini-2019 | Immagini 2019 | immagini.html, filtro 2019 (gallerie per giornata) |
| immagini-2020 | Immagini 2020 | immagini.html, filtro 2020 (gallerie per giornata) |
| immagini-2021 | Immagini 2021 | immagini.html, filtro 2021 (gallerie per giornata) |
| immagini-2022 | Immagini 2022 | immagini.html, filtro 2022 (gallerie per giornata) |
| immagini-2023 | Immagini 2023 | immagini.html, filtro 2023 (gallerie per giornata) |
| immagini-2024 | Immagini 2024 | immagini.html, filtro 2024 (gallerie per giornata) |
| informativa-privacy | Informativa privacy | non portato: privacy.html nuova |
| intervista-a-steve-della-casa-baff-2017 | Intervista a Steve Della Casa – BAFF 2017 | edizione-2017.html (sezione «Intervista a Steve Della Casa») |
| la-storia-del-festival | La storia del Festival | non portato: ospiti e numeri 2003-2014 sono già nelle pagine edizione-2003…2014 |
| le-sale | Le sale | non portato: luoghi.html nuova |
| ligabue-viva-litalia | Ligabue – Viva l’Italia | edizione-2018.html (sezione «Luciano Ligabue») |
| live | Live | escluso: solo un post Facebook incorporato (diretta del 9/10/2020) |
| lo-staff-del-festival | Lo staff del Festival | non portato: lo staff aggiornato è in festival.html |
| luoghi | LUOGHI | non portato: luoghi.html nuova |
| made-in-italy | Made in Italy | archivio.html (sezione) |
| made-in-italy-scuole | Made in Italy – Scuole | edizione-2018.html (sezione «Made in Italy – Scuole») |
| made-in-italy-scuole-2019 | MADE IN ITALY – SCUOLE 2019 | edizione-2019.html (sezione «Made in italy – scuole») |
| made-in-italy-scuole-2021 | Made in Italy Scuole 2021 | edizione-2021.html (sezione «Made in Italy Scuole») |
| made-in-italy-scuole-2022 | Made in Italy Scuole 2022 | edizione-2022.html (sezione «Made in Italy Scuole») |
| made-in-italy-scuole-2023 | Made in Italy Scuole 2023 | edizione-2023.html (sezione «Made in Italy Scuole») |
| made-in-italy-scuole-2024 | Made in Italy Scuole 2024 | edizione-2024.html (sezione «Made in Italy Scuole») |
| mare-fuori | Mare fuori | edizione-2023.html (sezione «Mare fuori») |
| mario-monicelli | Mario Monicelli | edizione-2015.html (sezione «Omaggio a Mario Monicelli») |
| massimo-ghini | Massimo Ghini | edizione-2021.html (sezione «Massimo Ghini») |
| master-class | Masterclass | edizione-2018.html (sezione «Premio Lello Bersani») |
| masterclass-2023 | Masterclass 2023 | edizione-2023.html (sezione «Masterclass») |
| masterclass-2024 | Masterclass 2024 | edizione-2024.html (sezione «Masterclass») |
| materiali-stampa | Materiali per la stampa | non portato: era solo lo zip del logo; stampa.html nuova |
| maurizio-nichetti | Maurizio Nichetti | edizione-2024.html (sezione «Maurizio Nichetti») |
| max-croci | Max Croci | edizione-2019.html (sezione «Max Croci») |
| mibart-multimedia-festival | MIBArt Multimedia Festival | edizione-2017.html (sezione «MIBArt Multimedia Festival») |
| nada-2 | Nada | edizione-2021.html (sezione «Nada») |
| omaggio-a-dino-risi | Omaggio a Dino Risi | edizione-2016.html (sezione «Omaggio a Dino Risi») |
| omaggio-a-toto | Omaggio a Totò | edizione-2017.html (sezione «Omaggio a Totò») |
| premio-baff-caffe-letterario | PREMIO BAFF-CAFFÈ LETTERARIO | edizione-2016.html (sezione «Premio baff-caffè letterario») |
| premio-lello-bersani | Premio Lello Bersani | edizione-2016.html (sezione «Premio Lello Bersani») |
| premio-stracult-a-luc-merenda | PREMIO STRACULT A LUC MERENDA | edizione-2019.html (sezione «Premio stracult a luc merenda») |
| privacy-policy | Privacy policy | non portato: privacy.html nuova |
| programma | PROGRAMMA | escluso: solo rimando al PDF del programma 2018 |
| programma-2015 | Programma 2015 | edizione-2015.html (sezione «Programma») |
| programma-2015-2 | Programma 2015 | escluso: doppione di programma-2015 |
| programma-2016 | Programma 2016 | edizione-2016.html (sezione «Programma») |
| programma-2017 | Programma 2017 | edizione-2017.html (sezione «Programma») |
| programma-2018 | Programma 2018 | edizione-2018.html (sezione «Programma») |
| programma-2019 | Programma 2019 | edizione-2019.html (sezione «Programma») |
| programma-2020 | Programma 2020 | edizione-2020.html (sezione «Programma») |
| programma-2021 | Programma 2021 | edizione-2021.html (sezione «Programma») |
| programma-2023 | Programma 2023 | edizione-2023.html (sezione «Programma») |
| programma-2024 | Programma 2024 | edizione-2024.html (sezione «Programma») |
| programma-2025 | Programa 2025 | edizione-2025.html (sezione «Programa») |
| prova-film-estate | prova film estate | escluso: pagina di prova |
| prova2 | Prova2 | escluso: pagina di prova |
| prpr | Prpr | escluso: pagina di prova |
| quelli-che-al-baff-2015 | Quelli che al Baff 2015 | edizione-2015.html (sezione «Quelli che al Baff») |
| rassegna-stampa | Rassegna stampa | escluso: rassegna stampa (articoli e PDF dei giornali, diritti degli editori) |
| rassegna-stampa-2016 | Rassegna stampa 2016 | escluso: rassegna stampa (articoli e PDF dei giornali, diritti degli editori) |
| rassegna-stampa-2017 | Rassegna stampa 2017 | escluso: rassegna stampa (articoli e PDF dei giornali, diritti degli editori) |
| rassegna-stampa-2018 | Rassegna stampa 2018 | escluso: rassegna stampa (articoli e PDF dei giornali, diritti degli editori) |
| rassegna-stampa-2019 | Rassegna stampa 2019 | escluso: rassegna stampa (articoli e PDF dei giornali, diritti degli editori) |
| rassegna-stampa-2020 | Rassegna stampa 2020 | escluso: rassegna stampa (articoli e PDF dei giornali, diritti degli editori) |
| rassegna-stampa-2021 | Rassegna stampa 2021 | escluso: rassegna stampa (articoli e PDF dei giornali, diritti degli editori) |
| rassegna-stampa-2022 | Rassegna stampa 2022 | escluso: rassegna stampa (articoli e PDF dei giornali, diritti degli editori) |
| rassegna-stampa-2023 | Rassegna stampa 2023 | escluso: rassegna stampa (articoli e PDF dei giornali, diritti degli editori) |
| rassegna-stampa-2024 | Rassegna stampa 2024 | escluso: rassegna stampa (articoli e PDF dei giornali, diritti degli editori) |
| segui-il-baff-su | Segui il Baff su… | escluso: link social, già nel piè di pagina |
| selfiemania | Selfiemania | edizione-2021.html (sezione «Selfiemania») |
| stampa | STAMPA | escluso: vuota |
| storia | STORIA | sostituita da storia.html (timeline) + archivio.html (schede edizioni); aggiunti i collegamenti alle edizioni |
| stracult | Stracult | edizione-2016.html (sezione «Stracult») |
| trasparenza | Trasparenza | non portato: trasparenza.html nuova (dati 2022-2023 già presenti) |
| video-per-stampa | Video per la stampa | escluso: vuota |
| vincitori-baff-2022 | Vincitori Baff 2022 | edizione-2022.html (sezione «I vincitori») |
| volontari-baff | Volontari Baff | archivio.html (sezione) |

Articoli (3): «BAFF 2025 – Il programma sta arrivando» e «Contest Visioni Future 2025» → `edizione-2025.html`;
«Biglietti BAFF 2026» non portato (informazione di servizio superata; il titolo dice 2026 ma le date sono quelle del 2025).

## Cosa resta fuori e perché
- **Rassegna stampa 2016-2024 e PDF dei giornali**: diritti degli editori.
- **Pagine di prova, vuote o doppie** (home, home-blog, home-prova, prova2, prpr, prova-film-estate, blog, stampa, video-per-stampa, programma-2015-2, live).
- **Pagine già coperte dal nuovo sito, più recente**: contatti, privacy, staff, sale e luoghi, trasparenza, festival/il cinema a Busto, chi siamo, materiali stampa.
- **Contenuti incorporati da servizi esterni**: catalogo 2015 (Issuu), post Facebook. I video YouTube/Vimeo diventano un collegamento «Guarda il video» (nessun lettore incorporato, quindi nessun cookie di terzi).
- **Email e cellulari personali** nel testo delle pagine vecchie: tolti (restano solo i recapiti istituzionali dove erano nei PDF).
- **Collegamenti a pagine del vecchio sito non portate** (es. rassegna stampa, catalogo): resta il testo, senza collegamento.
- 8 immagini dentro le pagine non scaricate il 4/12 (es. locandine 2024 «La Bête», «Sul più bello», «Felicità»): nella pagina non compaiono.
  In `selezione.html` la locandina di «Felicità» (che puntava al vecchio sito) è stata tolta: il riquadro resta senza immagine.

## Contraddizioni tra vecchio e nuovo sito (si è tenuto il nuovo, salvo il punto 1)
1. **Pagine edizione-2022…2025 sfasate di un anno.** Nel ramo di produzione `edizione-2025.html` diceva «XXIII edizione · 28 settembre – 6 ottobre 2024» con Bonello e Nichetti (che sono il 2024), `edizione-2022.html` diceva «XX edizione · settembre 2021» con Nada e Ghini (2021), ecc. Questo contraddice `storia.html` del nuovo sito (2024 = XXII, Bonello; 2022 = XX, Bille August) e il vecchio sito. Le pagine erano copie troncate (300 caratteri, con codici WordPress visibili) e non erano collegate da nessuna parte. Ho seguito `storia.html`: ogni pagina ora corrisponde all'anno del nome; nessun contenuto perso (schede ospite e date spostate all'anno giusto). **Da confermare.**
2. Home, schede edizioni: 2023 «Ospite d'onore: Paolo Virzì», 2024 «Ospiti: Nichetti, Tornatore, Frassica», 2019 «Ospite d'onore: Ferruccio Soleri», 2015 «Ospite d'onore: Pupi Avati», 2020 «Edizione digitale». Nel vecchio sito Virzì non compare nel 2023, Tornatore e Frassica compaiono nel programma 2025 (non 2024), Soleri non compare mai; il 2020 fu in sala (9-11 ottobre). Testi lasciati come sono.
3. Date 2017: la locandina dice 18-25 marzo, il programma del vecchio sito parte venerdì 17 marzo: nella pagina c'è 17-25 marzo.
4. Le date 2021-2024 nelle pagine edizione sono quelle del nuovo sito (es. 2023 «15-21 aprile»; la galleria vecchia inizia il 14 aprile con la conferenza).
5. Articolo «Biglietti BAFF 2026» del vecchio sito: titolo 2026, date 29 marzo – 5 aprile (2025). Non portato.

## Problemi già presenti nel ramo di produzione, non toccati
- `en/sponsor.html` usa `images/tavolo_unico_fixed.png`, che non c'è nel repo.
- `css/style.css` (testata della home) usa `images/Gemini_Generated_Image_vq9q8gvq9q8gvq9q.png`, che non c'è nel repo.
- `baff-mini.html` è un file rovinato (testo intercalato da commenti), non collegato.
- Le schede ospite usano foto di Wikimedia collegate da fuori e un `onerror` con apici tipografici (errore JavaScript): corretto solo nelle pagine edizione rifatte.

## Come rigenerare
Gli script sono fuori dal repo, in `/srv/claude/dati/lavoro-coordinatore/baff-lavoro/` (comune, didascalie, galleria, edizioni,
sostituisci, navigazione, verifica, prova). Ordine: `galleria.py`, `edizioni.py`, `sostituisci.py`, `navigazione.py`, `verifica.py`, `prova.py`.
