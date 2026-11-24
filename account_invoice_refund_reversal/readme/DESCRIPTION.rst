**Italiano**

Nella versione 14.0 di Odoo l'inversione di una nota di credito
(``out_refund`` / ``in_refund``) tramite la procedura standard crea una
registrazione contabile (``entry``) invece di una fattura.
Questo modulo fa in modo che venga creata una fattura cliente o fornitore,
collegata alla nota di credito tramite il campo ``reversed_entry_id``
("Inversione di"), come avviene in Odoo 18.

Il modulo si applica alla procedura di inversione standard: non serve un
pulsante dedicato e non sostituisce il modulo OCA
``account_invoice_refund_reinvoice``, che offre un pulsante separato per
ripristinare una nota di credito.

**English**

In Odoo 14.0 reversing a credit note (``out_refund`` / ``in_refund``) with the
standard reversal wizard creates a journal entry (``entry``) instead of an
invoice. This module creates a customer invoice or vendor bill instead, linked
to the credit note through ``reversed_entry_id`` ("Reversal of"), matching the
behavior of Odoo 18.

The module hooks the standard reversal flow: no dedicated button is required
and it does not replace the OCA ``account_invoice_refund_reinvoice`` module,
which offers a separate button to restore a credit note.
