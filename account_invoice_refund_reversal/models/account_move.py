# Copyright 2026 Sergio Corato <https://github.com/sergiocorato>
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo import models

REFUND_TO_INVOICE_TYPE = {
    "out_refund": "out_invoice",
    "in_refund": "in_invoice",
}


class AccountMove(models.Model):
    _inherit = "account.move"

    def _reverse_move_vals(self, default_values, cancel=True):
        """Reverse a credit note into an invoice instead of a journal entry.

        The reverse move keeps the link to the credit note it originates from
        through ``reversed_entry_id``, which ``_reverse_moves`` sets for every
        reverse move.
        """
        move_type = REFUND_TO_INVOICE_TYPE.get(self.move_type)
        if move_type:
            default_values["move_type"] = move_type
        return super()._reverse_move_vals(default_values, cancel=cancel)
