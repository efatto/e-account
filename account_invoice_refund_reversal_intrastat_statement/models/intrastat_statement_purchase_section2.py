# Copyright 2026 Sergio Corato <https://github.com/sergiocorato>
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo import api, models


class IntrastatStatementPurchaseSection2(models.Model):
    _inherit = "account.intrastat.statement.purchase.section2"

    @api.model
    def _prepare_statement_line(self, inv_intra_line, statement_id=None):
        """Set the adjustment sign and reference period of the reversal.

        A credit note is a negative adjustment (``-``); the invoice that
        reverses it is the opposite adjustment (``+``). Its reference period is
        the one of the reversed credit note, i.e. the period of the original
        bill.
        """
        res = super()._prepare_statement_line(inv_intra_line, statement_id)
        refund = inv_intra_line.invoice_id.reversed_entry_id
        if refund.move_type != "in_refund":
            return res
        res["sign_variation"] = "+"
        date = self._get_refund_reference_date(refund)
        if date and statement_id:
            res["year_id"] = date.year
            if statement_id.period_type == "T":
                res["quarterly"] = (date.month - 1) // 3 + 1
                res["month"] = False
            else:
                res["month"] = date.month
                res["quarterly"] = False
        return res
