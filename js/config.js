/**
 * BAFF — configurazione del sito (unico punto da modificare)
 *
 * web3formsKey: chiave di accesso di Web3Forms (https://web3forms.com).
 *   Finché è vuota, i moduli (contatti, stampa, accreditamenti, newsletter)
 *   NON inviano nulla e mostrano l'indirizzo email da usare.
 *   La chiave di Web3Forms è pubblica per natura (sta nel modulo HTML):
 *   le email arrivano solo all'indirizzo collegato alla chiave.
 * emailContatto: indirizzo mostrato ai visitatori quando il modulo non è attivo.
 */
window.BAFF_CONFIG = {
    web3formsKey: '',
    emailContatto: 'info@bafilmfestival.it'
};
