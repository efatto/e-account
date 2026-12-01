# Copyright 2026 Sergio Corato <https://github.com/sergiocorato>
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo import api, models


class AccountInvoiceIntrastat(models.Model):
    _inherit = "account.invoice.intrastat"

    @api.model
    def _get_refund_reversal_section(self, move, intrastat_code_type, invoice_type):
        """Return the adjustment section of a credit note reversal."""
        if (
            move
            and intrastat_code_type == "good"
            and move.reversed_entry_id.move_type in ("out_refund", "in_refund")
        ):
            if invoice_type == "out_invoice":
                return "sale_s2"
            if invoice_type == "in_invoice":
                return "purchase_s2"
        return False

    @api.depends(
        "invoice_id.reversed_entry_id.move_type",
        "intrastat_code_type",
    )
    def _compute_statement_section(self):
        """Compute the section per line.

        The core compute calls ``compute_statement_section`` on the whole
        recordset, so the section of the reversal cannot be resolved per line
        there.
        """
        res = super()._compute_statement_section()
        for line in self:
            invoice_type = (
                self.env.context.get("invoice_type") or line.invoice_id.move_type
            )
            intrastat_code_type = (
                self.env.context.get("intrastat_code_type") or line.intrastat_code_type
            )
            section = self._get_refund_reversal_section(
                line.invoice_id, intrastat_code_type, invoice_type
            )
            if section:
                line.statement_section = section
        return res
