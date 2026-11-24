# Copyright 2026 Sergio Corato <https://github.com/sergiocorato>
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo.tests import tagged

from odoo.addons.account.tests.common import AccountTestInvoicingCommon


@tagged("post_install", "-at_install")
class TestRefundReversalIntrastat(AccountTestInvoicingCommon):
    @classmethod
    def setUpClass(cls, chart_template_ref=None):
        super().setUpClass(chart_template_ref=chart_template_ref)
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

    def _create_invoice(self, move_type="out_invoice", intrastat=True):
        invoice = self.init_invoice(
            move_type, partner=self.partner_a, products=self.product_a
        )
        invoice.intrastat = intrastat
        invoice.action_post()
        return invoice

    def _reverse(self, move, refund_method="refund"):
        wizard = (
            self.env["account.move.reversal"]
            .with_context(active_model="account.move", active_ids=move.ids)
            .create({"date": move.date, "refund_method": refund_method})
        )
        action = wizard.reverse_moves()
        return self.env["account.move"].browse(action["res_id"])

    def test_intrastat_flag_and_lines_on_reversal(self):
        invoice = self._create_invoice()
        refund = self._reverse(invoice)
        self.assertTrue(refund.intrastat)
        refund.action_post()
        self.assertEqual(
            refund.intrastat_line_ids.mapped("statement_section"), ["sale_s2"]
        )

        reverse_invoice = self._reverse(refund)
        self.assertEqual(reverse_invoice.move_type, "out_invoice")
        self.assertTrue(reverse_invoice.intrastat)
        reverse_invoice.action_post()
        self.assertEqual(
            reverse_invoice.intrastat_line_ids.mapped("statement_section"),
            ["sale_s2"],
        )

    def test_intrastat_lines_on_cancel_reversal(self):
        """Cancel reversals are posted through ``_post`` by core."""
        invoice = self._create_invoice()
        refund = self._reverse(invoice, refund_method="cancel")
        self.assertEqual(refund.state, "posted")
        self.assertTrue(refund.intrastat)
        self.assertEqual(
            refund.intrastat_line_ids.mapped("statement_section"), ["sale_s2"]
        )

    def test_intrastat_flag_not_forced(self):
        invoice = self._create_invoice(intrastat=False)
        refund = self._reverse(invoice)
        self.assertFalse(refund.intrastat)
        self.assertFalse(refund.intrastat_line_ids)

    def test_intrastat_flag_on_vendor_reversal(self):
        invoice = self._create_invoice("in_invoice")
        refund = self._reverse(invoice)
        self.assertTrue(refund.intrastat)
        refund.action_post()
        self.assertEqual(
            refund.intrastat_line_ids.mapped("statement_section"),
            ["purchase_s2"],
        )
        reverse_invoice = self._reverse(refund)
        self.assertEqual(reverse_invoice.move_type, "in_invoice")
        self.assertTrue(reverse_invoice.intrastat)
        reverse_invoice.action_post()
        self.assertEqual(
            reverse_invoice.intrastat_line_ids.mapped("statement_section"),
            ["purchase_s2"],
        )
