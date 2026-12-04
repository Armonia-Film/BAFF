/* ============================================
   BAFF — Full-Text Static Search
   ============================================ */
(function() {
  'use strict';

  var SEARCH_INDEX = [
    {
      title: "Homepage",
      url: "index.html",
      section: "Home",
      body: "B.A. Film Festival Busto Arsizio XXIV edizione 21 28 marzo 2026 rivedi la XXIV edizione locandina Paolo Bacilieri XXV edizione annunciata presto archivio edizioni immagini rassegna stampa cinema Busto Arsizio"
    },
    {
      title: "Il Festival",
      url: "festival.html",
      section: "Festival",
      body: "Dal 2003 il cinema a Busto Arsizio Il B.A. Film Festival è una manifestazione cinematografica nata nel 2003 con lo scopo di valorizzare le produzioni italiane di qualità con particolare attenzione alle diverse professionalità che operano nel campo dell audiovisivo e di diffondere la cultura cinematografica attraverso proiezioni e laboratori per gli studenti Made in Italy Scuole e incontro ravvicinato tra grandi personalità del cinema e il pubblico B.A. Film Factory organizzazione staff"
    },
    {
      title: "Programma",
      url: "programma.html",
      section: "Programma",
      body: "Programma XXIV Edizione 21-28 Marzo 2026 Concorso Italiano cinema italiano contemporaneo 8 film in concorso Concorso Internazionale opere provenienti da tutto il mondo 10 film I Primi Passi dei Maestri retrospettiva opere prime grandi registi Eventi Speciali Masterclass registi attori incontri autori tavole rotonde proiezioni speciali Calendario proiezioni eventi giorno per giorno Cerimonia di apertura Cinema Teatro Sociale Masterclass cinema del reale Palazzo Marliani-Cicogna"
    },
    {
      title: "Eventi Speciali",
      url: "programma.html#eventi-speciali",
      section: "Programma",
      body: "Eventi Speciali Giovanardi album Scerbanenco romanzo fumetto cinema Chronology of Water Kristen Stewart Cannes anteprima italiana Un album italiano Gianluca Giovanardi omaggio alla grande tradizione cantautoriale italiana tra cinema e musica Scerbanenco noir graphic novel fumetti adattamento cinematografico La città che non dorme mai Milano"
    },
    {
      title: "Masterclass",
      url: "programma.html#masterclass",
      section: "Programma",
      body: "Masterclass XXIV edizione 2026 Lezione su Abel Ferrara Giulio Sangiorgio Il gesto delle mani Francesco Clerici Francesco Giullare di Dio Michelangelo Frammartino Omaggio a Frederick Wiseman Luca Mosso Afterlives Kevin B. Lee Canone effimero Gianluca e Massimiliano De Serio Istituto Cinematografico Michelangelo Antonioni Cinema Fratello Sole"
    },
    {
      title: "Fuori Orario",
      url: "programma.html#eventi-speciali",
      section: "Programma",
      body: "Fuori Orario Rai 3 Brebbia Ferri sperimentale avanguardia underground Il Damo cinema sperimentale cortometraggi ricerca visiva"
    },
    {
      title: "Prima di diventare grandi",
      url: "programma.html#prima-di-diventare-grandi",
      section: "Programma",
      body: "Prima di diventare grandi La ragazza nella nebbia Donato Carrisi Toni Servillo I tartassati Totò Aldo Fabrizi Steno Vanzina retrospettiva opere prime grandi registi maestri del cinema"
    },
    {
      title: "Visioni Future Lab",
      url: "programma.html#visioni-future-lab",
      section: "Programma",
      body: "Visioni Future Lab giovani cinema futuro laboratorio nuove generazioni sperimentazione tecnologia audiovisivo digitale"
    },
    {
      title: "BAFF in Libreria",
      url: "programma.html#baff-in-libreria",
      section: "Programma",
      body: "BAFF in Libreria libri saggi Flashback cinema americano anni 80 Inzaghi Checco Zalone Canova La fine della fine Ferrario Einaudi presentazioni libri autori editoria cinematografica"
    },
    {
      title: "Selezione Ufficiale",
      url: "selezione.html",
      section: "Selezione",
      body: "Selezione Ufficiale film in concorso XXIV edizione 2026 Concorso Italiano opere prime Concorso Internazionale opere prime film di chiusura Made in Italy Scuole Gioia mia Tienimi presente Una cosa vicina Waking Hours Le bambine Boys go to Jupiter Buffet Infinity Fantaisie Macdo Hundreds of Beavers"
    },
    {
      title: "Gioia mia",
      url: "selezione.html#concorso-italiano",
      section: "Selezione",
      body: "Gioia mia di Margherita Spampinato 2025   90 min   Drammatico Concorso Italiano XXIV edizione 2026 film selezione ufficiale"
    },
    {
      title: "Tienimi presente",
      url: "selezione.html#concorso-italiano",
      section: "Selezione",
      body: "Tienimi presente di Alberto Palmiero 2025   80 min   Commedia Concorso Italiano XXIV edizione 2026 film selezione ufficiale"
    },
    {
      title: "Una cosa vicina",
      url: "selezione.html#concorso-italiano",
      section: "Selezione",
      body: "Una cosa vicina di Loris Giuseppe Nese 2025   90 min   Drammatico Concorso Italiano XXIV edizione 2026 film selezione ufficiale"
    },
    {
      title: "Waking Hours",
      url: "selezione.html#concorso-italiano",
      section: "Selezione",
      body: "Waking Hours di Federico Cammarata e Filippo Foscarini 2025   78 min   Documentario Concorso Italiano XXIV edizione 2026 film selezione ufficiale"
    },
    {
      title: "Le bambine",
      url: "selezione.html#concorso-italiano",
      section: "Selezione",
      body: "Le bambine di Valentina Bertani e Nicole Bertani 2025   105 min   Drammatico Concorso Italiano XXIV edizione 2026 film selezione ufficiale"
    },
    {
      title: "Boys go to Jupiter",
      url: "selezione.html#concorso-internazionale",
      section: "Selezione",
      body: "Boys go to Jupiter di Julian Glander USA   2024   90 min   Animazione, Commedia Concorso Internazionale XXIV edizione 2026 film selezione ufficiale"
    },
    {
      title: "Buffet Infinity",
      url: "selezione.html#concorso-internazionale",
      section: "Selezione",
      body: "Buffet Infinity di Simon Glassman Canada   2025   100 min   Horror, Commedia Concorso Internazionale XXIV edizione 2026 film selezione ufficiale"
    },
    {
      title: "Fantaisie",
      url: "selezione.html#concorso-internazionale",
      section: "Selezione",
      body: "Fantaisie di Isabel Pagliai Francia   2025   79 min   Documentario Concorso Internazionale XXIV edizione 2026 film selezione ufficiale"
    },
    {
      title: "Macdo",
      url: "selezione.html#concorso-internazionale",
      section: "Selezione",
      body: "Macdo di Racornelia Ezell Messico, Grecia   2025   118 min   Commedia, Drammatico Concorso Internazionale XXIV edizione 2026 film selezione ufficiale"
    },
    {
      title: "Hundreds of Beavers",
      url: "selezione.html#film-chiusura",
      section: "Selezione",
      body: "Hundreds of Beavers di Mike Cheslik USA   2022   108 min   Commedia Film di chiusura XXIV edizione 2026 film selezione ufficiale"
    },
    {
      title: "Made in Italy — Scuole",
      url: "selezione.html#scuole",
      section: "Selezione",
      body: "Made in Italy Scuole Orfeo Gioia mia Tienimi presente La vita da grandi animazione coming of age studenti cortometraggi giovani talenti cinema scuole"
    },
    {
      title: "Ospiti",
      url: "ospiti.html",
      section: "Ospiti",
      body: "Ospiti della XXIV edizione 2026 Abel Ferrara ospite d onore Elisabetta Sgarbi Kevin B. Lee Mauro Ermanno Giovanardi masterclass Francesco Clerici Michelangelo Frammartino Frederick Wiseman Luca Mosso Gianluca e Massimiliano De Serio grandi ospiti del BAFF Ferzan Ozpetek Mario Monicelli Luciano Ligabue Enrico Vanzina Luc Merenda Massimo Ghini Nada Bille August Marco Bellocchio Jerzy Skolimowski Bertrand Bonello Maurizio Nichetti Dante Spinotti"
    },
    {
      title: "Giuria",
      url: "giuria.html",
      section: "Giuria",
      body: "Giuria XXIV edizione 2026 Concorso Internazionale Opere Prime redazione Spietati.it Luca Pacilio Concorso Italiano Opere Prime Il Salotto Monogatari Podcast Casaba Podcast critica cinematografica giurie"
    },
    {
      title: "News",
      url: "news.html",
      section: "News",
      body: "News notizie B.A. Film Festival XXIV edizione 2026 selezione ufficiale film di chiusura Hundreds of Beavers"
    },
    {
      title: "Pass e Accreditamenti",
      url: "accreditamenti.html",
      section: "Accreditamenti",
      body: "Accreditamenti accrediti accredito pass stampa giornalisti industria professionisti studenti richiesta accreditamento modulo"
    },
    {
      title: "Biglietti",
      url: "biglietteria.html",
      section: "Biglietteria",
      body: "Biglietti biglietteria prezzi ingresso singolo ridotto abbonamenti oooh.events"
    },
    {
      title: "Immagini",
      url: "immagini.html",
      section: "Immagini",
      body: "Immagini foto fotografie galleria archivio fotografico edizioni 2015 2016 2017 2018 2019 2020 2021 2022 2023 2024 BAFF"
    },
    {
      title: "Contatti",
      url: "contatti.html",
      section: "Contatti",
      body: "Contatti siamo qui per aiutarti Richiesta Accreditamento accrediti stampa industria studenti Richiesta Interviste materiali press kit richieste media Indirizzo Via Magenta 70 21052 Busto Arsizio VA Italia Email info@bafilmfestival.it telefono 0331 070847 lunedì venerdì 10 18 Scrivici modulo informazioni biglietteria collaborazione proposta artistica ufficio stampa altro"
    },
    {
      title: "Area Stampa",
      url: "stampa.html",
      section: "Stampa",
      body: "Area Stampa rassegna copertura mediatica festival articoli servizi Il Manifesto Astrid Saints tormentoni horror favola nera Ciak Bertrand Bonello premiato BAFF Michelle Pfeiffer BAFF 2024 TGR Buongiorno Regione BAFF 2023 IRIS Note di Cinema rassegna stampa cartacea Malpensa24 L informazione online"
    },
    {
      title: "Friends — Sponsor",
      url: "sponsor.html",
      section: "Sponsor",
      body: "Friends partner rendono possibile il festival B.A. Film Festival aziende enti istituzioni cinema cultura Busto Arsizio proiezioni eventi masterclass attività formative Official Partner Sponsor Istituzionali Main Sponsor sponsor sostenitori Montesino"
    },
    {
      title: "Biglietti e prezzi",
      url: "shop.html",
      section: "Shop",
      body: "Biglietti prezzi della XXIV edizione 2026 singolo ingresso ridotto disponibili al festival scrivici per acquistare info@bafilmfestival.it"
    },
    {
      title: "I Luoghi del Festival",
      url: "luoghi.html",
      section: "Luoghi",
      body: "I Luoghi del Festival sale cinematografiche Busto Arsizio dintorni Cinema Teatro Fratello Sole Via D Azeglio Cinema Lux Piazza San Donato Cinema Teatro Manzoni Via Calatafimi Teatro Sociale Delia Cajelli Piazza Plebiscito sala principale eventi premiazioni Cinema San Giovanni Bosco Via Bergamo Cinelandia Corso Sempione Villa Calcaterra Istituto Antonioni Via Magenta sede principale Spazio Festival Piazza San Giovanni Biblioteca Comunale G.B. Roggia Sala Monaco Via Marliani Legnano Sala Ratti Corso Magenta Castellanza Cinema Teatro Dante Via Dante Alighieri Varese Camera di Commercio Sala Campiotti Piazza Monte Grappa treno Milano linea S5 S6 autostrada A8"
    },
    {
      title: "La Storia del Festival",
      url: "storia.html",
      section: "Storia",
      body: "La Storia del Festival vent anni di cinema a Busto Arsizio B.A. Film Festival nasce nel 2003 passione gruppo appassionati cinema oltre vent anni centinaia di film masterclass omaggi grandi maestri cinema italiano e internazionale punto di riferimento cinema d autore nord Italia edizioni 2024 XXII 2023 XXI 2022 XX 2021 XIX 2020 XVIII 2019 XVII 2018 XVI 2017 XV 2016 XIV 2015 XIII 2014 XII 2013 XI 2012 X 2011 IX 2010 VIII 2009 VII 2008 VI 2007 V 2006 IV 2005 III 2004 II 2003 I edizione locandine"
    },
    {
      title: "Archivio edizioni",
      url: "archivio.html",
      section: "Archivio",
      body: "Archivio edizioni tutte le edizioni del B.A. Film Festival dal 2003 al 2026 storia locandine premiati ospiti Made in Italy giornate del cinema di animazione volontari gallerie fotografiche"
    },
    {
      title: "Edizione 2025 (XXIII edizione)",
      url: "edizione-2025.html",
      section: "Archivio",
      body: "BAFF 2025 XXIII edizione archivio edizione XXIII Edizione BAFF 2025 29 marzo – 5 aprile 2025 · Busto Arsizio"
    },
    {
      title: "Edizione 2024 (XXII edizione)",
      url: "edizione-2024.html",
      section: "Archivio",
      body: "BAFF 2024 XXII edizione archivio edizione XXII Edizione BAFF 2024 28 settembre – 5 ottobre 2024 · Busto Arsizio Ospiti: Bertrand Bonello, Maurizio Nichetti, Dante Spinotti  Premio regista dell'anno a Bertrand Bonello  Miglior Opera Prima: \"Gli oceani sono i veri continenti\"  Ospite: Maurizio Nichetti  Premio Dino Ceccuzzi a Dante Spinotti  Direzione artistica: Giulio Sangiorgio"
    },
    {
      title: "Edizione 2023 (XXI edizione)",
      url: "edizione-2023.html",
      section: "Archivio",
      body: "BAFF 2023 XXI edizione archivio edizione XXI Edizione BAFF 2023 15 – 21 aprile 2023 · Busto Arsizio Ospiti: Marco Bellocchio, Jerzy Skolimowski  Premio Dino Ceccuzzi a Marco Bellocchio  Ospite internazionale: Jerzy Skolimowski  Direzione artistica: Steve Della Casa e Paola Poli"
    },
    {
      title: "Edizione 2022 (XX edizione)",
      url: "edizione-2022.html",
      section: "Archivio",
      body: "BAFF 2022 XX edizione archivio edizione XX Edizione BAFF 2022 2 – 9 aprile 2022 · Busto Arsizio Ospiti: Bille August  Ventennale del festival  Ospite internazionale: Bille August (premio Oscar)  5 film Made in Italy in concorso  5 sale cinematografiche"
    },
    {
      title: "Edizione 2021 (XIX edizione)",
      url: "edizione-2021.html",
      section: "Archivio",
      body: "BAFF 2021 XIX edizione archivio edizione XIX Edizione BAFF 2021 16 – 18 settembre e 8 – 12 novembre 2021 · Busto Arsizio Ospiti: Nada, Massimo Ghini  Omaggio a Roberto Rossellini  Ospiti: Massimo Ghini , Nada  2 Masterclass. 4 sale"
    },
    {
      title: "Edizione 2020 (XVIII edizione)",
      url: "edizione-2020.html",
      section: "Archivio",
      body: "BAFF 2020 XVIII edizione archivio edizione XVIII Edizione BAFF 2020 9 – 11 ottobre 2020 · Busto Arsizio  Edizione ridotta per Covid-19  3 serate evento. 2 sale cinematografiche"
    },
    {
      title: "Edizione 2019 (XVII edizione)",
      url: "edizione-2019.html",
      section: "Archivio",
      body: "BAFF 2019 XVII edizione archivio edizione XVII Edizione BAFF 2019 30 marzo – 6 aprile 2019 · Busto Arsizio  Miglior Film: \"Il Primo Re\" di Matteo Rovere  Premio Stracult a Luc Merenda  6 pellicole Made in Italy"
    },
    {
      title: "Edizione 2018 (XVI edizione)",
      url: "edizione-2018.html",
      section: "Archivio",
      body: "BAFF 2018 XVI edizione archivio edizione XVI Edizione BAFF 2018 5 – 12 maggio 2018 · Busto Arsizio  Premio Platinum a Luciano Ligabue  Miglior Film: \"Come un gatto in tangenziale\"  10 pellicole Made in Italy"
    },
    {
      title: "Edizione 2017 (XV edizione)",
      url: "edizione-2017.html",
      section: "Archivio",
      body: "BAFF 2017 XV edizione archivio edizione XV Edizione BAFF 2017 17 – 25 marzo 2017 · Busto Arsizio  Miglior Film: \"Indivisibili\" di Edoardo De Angelis  Premio Lello Bersani a Valerio Caprara  9 pellicole Made in Italy"
    },
    {
      title: "Edizione 2016 (XIV edizione)",
      url: "edizione-2016.html",
      section: "Archivio",
      body: "BAFF 2016 XIV edizione archivio edizione XIV Edizione BAFF 2016 12 – 19 marzo 2016 · Busto Arsizio  Premio Platinum a Laura Morante  Miglior film e regia: \"Perfetti sconosciuti\" di Paolo Genovese  9 pellicole Made in Italy"
    },
    {
      title: "Edizione 2015 (XIII edizione)",
      url: "edizione-2015.html",
      section: "Archivio",
      body: "BAFF 2015 XIII edizione archivio edizione XIII Edizione BAFF 2015 18 – 24 aprile 2015 · Busto Arsizio  Miglior Film: \"Il nome del figlio\" di Francesca Archibugi  Premio Platinum Dino Ceccuzzi  7 pellicole Made in Italy"
    },
    {
      title: "Edizione 2014 (XII edizione)",
      url: "edizione-2014.html",
      section: "Archivio",
      body: "BAFF 2014 XII edizione archivio edizione XII Edizione BAFF 2014 Busto Arsizio  Nuovo direttore artistico: Steve della Casa  Ospiti: Vittoria Puccini , Geppi Cucciari , Ferzan Ozpetek , Francesco De Gregori , Claudio Amendola , Marco Giallini , Francesca Neri , Sydney Sibilia"
    },
    {
      title: "Edizione 2013 (XI edizione)",
      url: "edizione-2013.html",
      section: "Archivio",
      body: "BAFF 2013 XI edizione archivio edizione XI Edizione BAFF 2013 Busto Arsizio  Omaggio a Federico Fellini  7 pellicole in concorso"
    },
    {
      title: "Edizione 2012 (X edizione)",
      url: "edizione-2012.html",
      section: "Archivio",
      body: "BAFF 2012 X edizione archivio edizione X Edizione BAFF 2012 Busto Arsizio  Omaggio: Erica Blanc  9 pellicole in concorso"
    },
    {
      title: "Edizione 2011 (IX edizione)",
      url: "edizione-2011.html",
      section: "Archivio",
      body: "BAFF 2011 IX edizione archivio edizione IX Edizione BAFF 2011 Busto Arsizio  Omaggio a Dino De Laurentiis  10 pellicole in concorso"
    },
    {
      title: "Edizione 2010 (VIII edizione)",
      url: "edizione-2010.html",
      section: "Archivio",
      body: "BAFF 2010 VIII edizione archivio edizione VIII Edizione BAFF 2010 Busto Arsizio  Ospiti: Luciano Vincenzoni  10 pellicole in concorso"
    },
    {
      title: "Edizione 2009 (VII edizione)",
      url: "edizione-2009.html",
      section: "Archivio",
      body: "BAFF 2009 VII edizione archivio edizione VII Edizione BAFF 2009 Busto Arsizio  Omaggio a Florestano Vancini  9 pellicole in concorso"
    },
    {
      title: "Edizione 2008 (VI edizione)",
      url: "edizione-2008.html",
      section: "Archivio",
      body: "BAFF 2008 VI edizione archivio edizione VI Edizione BAFF 2008 Busto Arsizio  Omaggio a Michelangelo Antonioni  10 pellicole in concorso"
    },
    {
      title: "Edizione 2007 (V edizione)",
      url: "edizione-2007.html",
      section: "Archivio",
      body: "BAFF 2007 V edizione archivio edizione V Edizione BAFF 2007 Busto Arsizio  Ospiti: Bruno Bozzetto  10 pellicole in concorso  11 pellicole per le scuole"
    },
    {
      title: "Edizione 2006 (IV edizione)",
      url: "edizione-2006.html",
      section: "Archivio",
      body: "BAFF 2006 IV edizione archivio edizione IV Edizione BAFF 2006 Busto Arsizio  8 pellicole in anteprima in concorso  7 pellicole per le scuole"
    },
    {
      title: "Edizione 2005 (III edizione)",
      url: "edizione-2005.html",
      section: "Archivio",
      body: "BAFF 2005 III edizione archivio edizione III Edizione BAFF 2005 Busto Arsizio  Omaggio a Francis Ford Coppola  8 pellicole in anteprima"
    },
    {
      title: "Edizione 2004 (II edizione)",
      url: "edizione-2004.html",
      section: "Archivio",
      body: "BAFF 2004 II edizione archivio edizione II Edizione BAFF 2004 Busto Arsizio  Ospiti: Pupi Avati , Maurizio Costanzo , Ennio Morricone  10 pellicole in concorso  17 premi assegnati"
    },
    {
      title: "Edizione 2003 (I edizione)",
      url: "edizione-2003.html",
      section: "Archivio",
      body: "BAFF 2003 I edizione archivio edizione I Edizione BAFF 2003 Busto Arsizio  Prima edizione del B.A. Film Festival  Direttore artistico: Vittorio Giacci"
    },
    {
      title: "Rassegna stampa",
      url: "rassegna-stampa.html",
      section: "Rassegna stampa",
      body: "Rassegna stampa articoli giornali dicono di noi testate La Prealpina La Provincia di Varese VareseNews Legnanonews Il Giorno Ciak Corriere della Sera Il Sole 24 Ore La Stampa il manifesto Cinecittà News Film TV articoli PDF per anno 2015 2016 2017 2018 2019 2020 2021 2022 2023 2024"
    },
    {
      title: "Comunicati Stampa",
      url: "comunicati.html",
      section: "Stampa",
      body: "Comunicati Stampa notizie ufficiali B.A. Film Festival comunicati stampa Ufficio stampa Emilia Carnaghi Storyfinders Lionella Bianca Fiorillo info@bafilmfestival.it 0331 070847 XXIV edizione 2026 2025 annuncio edizione B.A. Film Factory date programma preliminare Busto Arsizio"
    },
    {
      title: "Trasparenza",
      url: "trasparenza.html",
      section: "Trasparenza",
      body: "Trasparenza finanziamenti pubblici contributi istituzionali normativa trasparenza B.A. Film Factory Regione Lombardia bando promozione educativa culturale DG Cinema MiC Ministero della Cultura bilancio rendiconto"
    },
    {
      title: "Privacy Policy",
      url: "privacy.html",
      section: "Legale",
      body: "Privacy Policy informativa sul trattamento dei dati personali GDPR protezione dati cookie consenso diritti interessati B.A. Film Factory titolare trattamento"
    },
    {
      title: "Note Legali",
      url: "note-legali.html",
      section: "Legale",
      body: "Note Legali condizioni utilizzo sito web proprietà intellettuale copyright contenuti B.A. Film Festival responsabilità limitazioni"
    },
    {
      title: "Cookie Policy",
      url: "cookie.html",
      section: "Legale",
      body: "Cookie Policy informativa utilizzo cookie tecnici analitici profilazione consenso preferenze navigazione GDPR B.A. Film Festival"
    }
  ];

  function normalize(str) {
    return str.toLowerCase()
      .replace(/[àáâãäå]/g, 'a')
      .replace(/[èéêë]/g, 'e')
      .replace(/[ìíîï]/g, 'i')
      .replace(/[òóôõö]/g, 'o')
      .replace(/[ùúûü]/g, 'u')
      .replace(/[^a-z0-9\s]/g, ' ')
      .replace(/\s+/g, ' ')
      .trim();
  }

  function getExcerpt(body, query, maxLen) {
    maxLen = maxLen || 120;
    var normalBody = normalize(body);
    var normalQuery = normalize(query);
    var terms = normalQuery.split(/\s+/).filter(Boolean);
    // Find best position — prefer first matched term
    var bestPos = -1;
    for (var t = 0; t < terms.length; t++) {
      var pos = normalBody.indexOf(terms[t]);
      if (pos !== -1 && (bestPos === -1 || pos < bestPos)) {
        bestPos = pos;
      }
    }
    if (bestPos === -1) bestPos = 0;
    // Map position back from normalized to original body
    // Since normalization is char-by-char, positions correspond closely
    var start = Math.max(0, bestPos - 40);
    var end = Math.min(body.length, start + maxLen);
    if (start > 0) {
      // Move to next word boundary
      var spaceIdx = body.indexOf(' ', start);
      if (spaceIdx !== -1 && spaceIdx < start + 15) start = spaceIdx + 1;
    }
    var excerpt = body.substring(start, end);
    if (start > 0) excerpt = '\u2026' + excerpt;
    if (end < body.length) excerpt = excerpt + '\u2026';
    // Highlight matched terms in excerpt
    terms.forEach(function(term) {
      if (term.length < 2) return;
      var regex = new RegExp('(' + term.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + ')', 'gi');
      excerpt = excerpt.replace(regex, '<strong>$1</strong>');
    });
    return excerpt;
  }

  function search(query) {
    if (!query || query.trim().length < 2) return [];
    var terms = normalize(query).split(/\s+/).filter(Boolean);
    var results = [];
    SEARCH_INDEX.forEach(function(item) {
      var haystackTitle = normalize(item.title);
      var haystackBody = normalize(item.body);
      var haystack = haystackTitle + ' ' + haystackBody;
      var score = 0;
      var matchedTerms = 0;
      terms.forEach(function(term) {
        if (haystack.indexOf(term) !== -1) {
          matchedTerms++;
          // Title matches worth more
          if (haystackTitle.indexOf(term) !== -1) {
            score += 10;
          }
          // Body matches
          var bodyIdx = 0;
          var bodyCount = 0;
          while ((bodyIdx = haystackBody.indexOf(term, bodyIdx)) !== -1) {
            bodyCount++;
            bodyIdx += term.length;
          }
          score += Math.min(bodyCount, 5);
        }
      });
      // All terms must match for multi-word queries
      if (terms.length > 1 && matchedTerms < terms.length) {
        score = 0;
      }
      if (score > 0) {
        results.push({
          item: item,
          score: score,
          excerpt: getExcerpt(item.body, query)
        });
      }
    });
    results.sort(function(a, b) { return b.score - a.score; });
    return results.slice(0, 10);
  }

  function escapeHtml(str) {
    return str.replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
  }

  function initSearch() {
    var overlay = document.getElementById('searchOverlay');
    var input = document.getElementById('searchInput');
    var resultsEl = document.getElementById('searchResults');
    var closeBtns = document.querySelectorAll('.search-close, #searchOverlayBackdrop');
    var openBtns = document.querySelectorAll('.search-trigger');

    if (!overlay || !input) return;

    function openSearch() {
      overlay.classList.add('is-open');
      document.body.style.overflow = 'hidden';
      setTimeout(function() { input.focus(); }, 100);
    }

    function closeSearch() {
      overlay.classList.remove('is-open');
      document.body.style.overflow = '';
      input.value = '';
      resultsEl.innerHTML = '';
    }

    openBtns.forEach(function(btn) {
      btn.addEventListener('click', function(e) {
        e.preventDefault();
        openSearch();
      });
    });

    closeBtns.forEach(function(btn) {
      btn.addEventListener('click', closeSearch);
    });

    document.addEventListener('keydown', function(e) {
      if (e.key === 'Escape') closeSearch();
    });

    var debounceTimer;
    input.addEventListener('input', function() {
      clearTimeout(debounceTimer);
      debounceTimer = setTimeout(function() {
        var query = input.value.trim();
        if (query.length < 2) {
          resultsEl.innerHTML = '<p class="search-overlay__hint">Digita almeno 2 caratteri\u2026</p>';
          return;
        }
        var found = search(query);
        if (found.length === 0) {
          resultsEl.innerHTML = '<p class="search-overlay__hint">Nessun risultato per \u201c<strong>' + escapeHtml(query) + '</strong>\u201d</p>';
          return;
        }
        var html = '<ul class="search-overlay__list">';
        found.forEach(function(r) {
          html += '<li><a href="' + r.item.url + '" class="search-overlay__result">'
            + '<div class="search-overlay__result-info">'
            + '<span class="search-overlay__result-title">' + escapeHtml(r.item.title) + '</span>'
            + '<span class="search-overlay__result-section">' + escapeHtml(r.item.section) + '</span>'
            + '<span class="search-overlay__result-excerpt">' + r.excerpt + '</span>'
            + '</div>'
            + '<svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M5 12h14M12 5l7 7-7 7"/></svg>'
            + '</a></li>';
        });
        html += '</ul>';
        resultsEl.innerHTML = html;

        resultsEl.querySelectorAll('a').forEach(function(a) {
          a.addEventListener('click', closeSearch);
        });
      }, 150);
    });
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', initSearch);
  } else {
    initSearch();
  }
})();
