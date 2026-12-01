# Copyright 2026 Sergio Corato <https://github.com/sergiocorato>
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo import models


class AccountMove(models.Model):
    _inherit = "account.move"

    def _reverse_moves(self, default_values_list=None, cancel=False):
        """Keep the Intrastat flag on the reverse move.

        The ``intrastat`` field is not copied by ``copy_data`` (``copy=False``),
        so without this the credit note and the invoice that reverses it would
        silently be excluded from the Intrastat statement.
        """
        if not default_values_list:
            default_values_list = [{} for _move in self]
        for move, default_values in zip(self, default_values_list, strict=False):
            if move.intrastat:
                default_values.setdefault("intrastat", True)
        return super()._reverse_moves(default_values_list, cancel=cancel)
