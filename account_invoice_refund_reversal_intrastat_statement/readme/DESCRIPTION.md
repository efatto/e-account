**Italiano**

La fattura che inverte una nota di credito è la rettifica opposta della nota
di credito: va quindi nella sezione 2 (beni) della dichiarazione Intrastat, con
segno di rettifica ``+``, e non nella sezione 1 come una nuova cessione.

Questo modulo ponte, installato automaticamente quando sono presenti
``account_invoice_refund_reversal_intrastat`` e
``l10n_it_intrastat_statement``, imposta il segno ``+`` sulla riga di sezione 2,
ne imposta il mese o il trimestre di riferimento a quello della fattura
originale e lascia la rettifica positiva nella sezione 2, senza compensarla
come una nota di credito. Se la nota di credito non ha il collegamento
``reversed_entry_id``, il documento originale viene ricercato nel riferimento
della nota di credito.

**English**

The invoice that reverses a credit note is the opposite adjustment of the
credit note: it belongs to section 2 (goods) of the Intrastat statement, with
adjustment sign ``+``, not to section 1 as a new sale.

This bridge module, automatically installed when both
``account_invoice_refund_reversal_intrastat`` and
``l10n_it_intrastat_statement`` are available, sets the ``+`` sign on the
section 2 line, sets its reference month or quarter to the one of the original
invoice and keeps the positive adjustment in section 2 instead of compensating
it as a credit note. If the credit note has no ``reversed_entry_id`` link, the
original document is searched in the credit note reference.
