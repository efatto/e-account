**Italiano**

Sulle fatture e sulle fatture fornitore il campo ``reversed_entry_id``
("Inversione di") mostra la nota di credito invertita dalla fattura. Odoo
mostra il campo solo sulle registrazioni contabili; questo modulo lo aggiunge
alla scheda *Altre informazioni* delle fatture, dove il collegamento alla nota
di credito è utile per la riconciliazione.

Nella serie 14.0 il modulo faceva creare una fattura dall'inversione di una
nota di credito: da Odoo 18 lo fa il core, quindi qui il modulo aggiunge solo
il campo al form. Non modifica il flusso di inversione, non richiede un
pulsante dedicato e non sostituisce il modulo OCA
``account_invoice_refund_reinvoice``, che offre un pulsante separato per
ripristinare una nota di credito.

**English**

On invoices and vendor bills the ``reversed_entry_id`` field ("Reversal of")
shows the credit note the invoice reverses. Odoo shows the field on journal
entries only; this module adds it to the *Other Info* tab of invoices, where
the link to the credit note is useful for reconciliation.

On the 14.0 series the module made the reversal of a credit note create an
invoice: Odoo 18 core does it, so here the module only adds the field to the
form. It does not change the reversal flow, needs no dedicated button and does
not replace the OCA ``account_invoice_refund_reinvoice`` module, which offers a
separate button to restore a credit note.
