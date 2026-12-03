Questo modulo aggiunge i dati relativi all'Intrastat nelle righe della fattura tramite un bottone:

.. image:: ../static/description/bottone.png
    :alt: Bottone

nel formato:

HS CODE: 39174000 COUNTRY OF ORIGIN: Italy NET WEIGHT: 1,050 kg AMOUNT: € 94,29

Nel caso il codice HS sia mancante nel prodotto, verrà indicato MISSING.

Il campo nazione di origine viene preso dal prodotto, in mancanza dal primo fornitore, in ultima istanza dall'azienda.

Il riepilogo in narrazione separa i codici HS per nazione di origine: lo stesso
codice HS proveniente da nazioni diverse non viene accorpato, e ogni nazione ha
il proprio totale:

::

    HS Codes:

    China
    39172210: 1,50 kg | 50,00 €
    73269098: 0,50 kg | 25,00 €
    TOT China: 2,00 kg | 75,00 €

    Italy
    39172210: 3,00 kg | 100,00 €
    TOT Italy: 3,00 kg | 100,00 €

    GRAN TOT: 5,00 kg | 175,00 €

Il totale complessivo è riportato solo quando le nazioni di origine sono più di una.

L'inserimento dei dati sostituisce l'intera narrazione del documento: la rimozione
elimina tutto quanto segue l'intestazione HS Codes.

È possibile rimuovere i dati Intrastat con il bottone:

.. image:: ../static/description/bottone_rimuovi.png
    :alt: Bottone rimozione
