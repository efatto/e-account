# Copyright 2026 Sergio Corato <https://github.com/sergiocorato>
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo import models


class AccountMove(models.Model):
    _inherit = "account.move"

    def _reverse_move_vals(self, default_values, cancel=True):
        """Keep the Intrastat flag on the reverse move.

        The ``intrastat`` field is not copied by ``copy_data`` (``copy=False``),
        so without this the credit note and the invoice that reverses it would
        silently be excluded from the Intrastat statement.
        """
        if self.intrastat:
            default_values["intrastat"] = True
        return super()._reverse_move_vals(default_values, cancel=cancel)

    def _post(self, soft=True):
        """Compute Intrastat lines for posted reverse moves.

        ``action_post`` computes the lines, but core posts reversals done with
        the cancel method (and the auto-post cron) through ``_post`` directly,
        which would leave a flagged move without Intrastat lines.
        """
        res = super()._post(soft=soft)
        for move in self.filtered(
            lambda move: move.intrastat and not move.intrastat_line_ids
        ):
            move.compute_intrastat_lines()
        return res

    def _get_intrastat_lines_to_split(self):
        """Expose the move to ``compute_statement_section``.

        The section is computed on an empty ``account.invoice.intrastat``
        recordset, so the move is passed through the context.
        """
        return super(
            AccountMove, self.with_context(intrastat_move_id=self.id)
        )._get_intrastat_lines_to_split()
