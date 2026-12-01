# Copyright 2026 Sergio Corato <https://github.com/sergiocorato>
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo import fields
from odoo.tests import tagged

from odoo.addons.account.tests.common import AccountTestInvoicingCommon


@tagged("post_install", "-at_install")
class TestRefundReversalIntrastat(AccountTestInvoicingCommon):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.company = cls.company_data["company"]
        cls.company.write(
            {
                "intrastat_purchase_transaction_nature_id": cls.env.ref(
                    "l10n_it_intrastat.code_8"
                ).id,
                "intrastat_sale_transaction_nature_id": cls.env.ref(
                    "l10n_it_intrastat.code_9"
                ).id,
            }
        )
        cls.product_a.write(
            {
                "intrastat_type": "good",
                "intrastat_code_id": cls.env.ref(
                    "l10n_it_intrastat.intrastat_category_2014_01012100"
                ).id,
            }
        )
        cls.partner_a.write(
            {
                "country_id": cls.env.ref("base.lv").id,
                "vat": "LV40003844254",
            }
        )

    def _make_invoice(self, move_type="out_invoice", intrastat=True):
        return self._create_invoice_one_line(
            move_type=move_type,
            product_id=self.product_a,
            intrastat=intrastat,
            post=True,
        )

    def test_intrastat_flag_and_lines_on_reversal(self):
        invoice = self._make_invoice()
        refund = self._reverse_invoice(invoice)
        self.assertTrue(refund.intrastat)
        refund.action_post()
        self.assertEqual(
            refund.intrastat_line_ids.mapped("statement_section"), ["sale_s2"]
        )

        reverse_invoice = self._reverse_invoice(refund)
        self.assertEqual(reverse_invoice.move_type, "out_invoice")
        self.assertTrue(reverse_invoice.intrastat)
        reverse_invoice.action_post()
        self.assertEqual(
            reverse_invoice.intrastat_line_ids.mapped("statement_section"),
            ["sale_s2"],
        )

    def test_intrastat_lines_on_cancel_reversal(self):
        """The flag is propagated on cancel reversals, which core posts."""
        invoice = self._make_invoice()
        refund = invoice._reverse_moves([{}], cancel=True)
        self.assertEqual(refund.state, "posted")
        self.assertTrue(refund.intrastat)
        self.assertEqual(
            refund.intrastat_line_ids.mapped("statement_section"), ["sale_s2"]
        )

    def test_intrastat_flag_multi_reversal(self):
        """A batch reversal keeps the flag of each original move."""
        flagged = self._make_invoice()
        unflagged = self._make_invoice(intrastat=False)
        moves = flagged | unflagged
        wizard = (
            self.env["account.move.reversal"]
            .with_context(active_model="account.move", active_ids=moves.ids)
            .create(
                {
                    "journal_id": flagged.journal_id.id,
                    "date": fields.Date.today(),
                    "reason": "Test reversal",
                }
            )
        )
        wizard.reverse_moves()
        reversal_by_original = {
            move.reversed_entry_id: move for move in wizard.new_move_ids
        }
        self.assertTrue(reversal_by_original[flagged].intrastat)
        self.assertFalse(reversal_by_original[unflagged].intrastat)

    def test_intrastat_flag_on_vendor_reversal(self):
        invoice = self._make_invoice("in_invoice")
        refund = self._reverse_invoice(invoice)
        self.assertTrue(refund.intrastat)
        refund.action_post()
        self.assertEqual(
            refund.intrastat_line_ids.mapped("statement_section"),
            ["purchase_s2"],
        )
        reverse_invoice = self._reverse_invoice(refund)
        self.assertEqual(reverse_invoice.move_type, "in_invoice")
        self.assertTrue(reverse_invoice.intrastat)
        reverse_invoice.action_post()
        self.assertEqual(
            reverse_invoice.intrastat_line_ids.mapped("statement_section"),
            ["purchase_s2"],
        )
