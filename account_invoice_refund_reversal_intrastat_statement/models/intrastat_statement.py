# Copyright 2026 Sergio Corato <https://github.com/sergiocorato>
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo import models


class AccountIntrastatStatement(models.Model):
    _inherit = "account.intrastat.statement"

    def refund_line(self, line, to_ref_obj):
        """Keep positive adjustments in section 2.

        ``refund_line`` compensates a section 2 credit note against a section 1
        line. The invoice that reverses a credit note is a positive adjustment
        (``sign_variation = "+"``) and must stay in section 2, so it is not
        compensated.
        """
        if "sign_variation" in line._fields and line.sign_variation == "+":
            return False
        return super().refund_line(line, to_ref_obj)
