# Copyright 2026 Sergio Corato <https://github.com/sergiocorato>
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

import re

from odoo import models


class IntrastatStatementSection(models.AbstractModel):
    _inherit = "account.intrastat.statement.section"

    def _get_refund_reference_date(self, refund):
        """Return the reference date of the credit note being reversed.

        The normal link is ``reversed_entry_id``: the credit note points to the
        original invoice. When the credit note was created without that link,
        fall back to the original document name contained in its reference.
        """
        original = refund.reversed_entry_id
        if original:
            return original.invoice_date or original.date
        for text in (refund.invoice_origin, refund.ref):
            if not text:
                continue
            for token in re.findall(r"[\w/.-]+", text):
                original = self.env["account.move"].search(
                    [
                        ("name", "=", token),
                        ("move_type", "in", ("out_invoice", "in_invoice")),
                        ("company_id", "=", refund.company_id.id),
                    ],
                    limit=1,
                )
                if original:
                    return original.invoice_date or original.date
        return refund.invoice_date or refund.date
