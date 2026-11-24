# Copyright 2026 Sergio Corato <https://github.com/sergiocorato>
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from lxml import etree

from odoo.tests import tagged

from odoo.addons.account.tests.common import AccountTestInvoicingCommon


@tagged("post_install", "-at_install")
class TestRefundReversal(AccountTestInvoicingCommon):
    @classmethod
    def setUpClass(cls, chart_template_ref=None):
        super().setUpClass(chart_template_ref=chart_template_ref)
        cls.out_refund = cls.init_invoice(
            "out_refund", products=cls.product_a, post=True
        )
        cls.in_refund = cls.init_invoice("in_refund", products=cls.product_a, post=True)

    def _reverse(self, move, refund_method="refund"):
        wizard = (
            self.env["account.move.reversal"]
            .with_context(active_model="account.move", active_ids=move.ids)
            .create(
                {
                    "date": move.date,
                    "refund_method": refund_method,
                    "reason": "Test reversal",
                }
            )
        )
        action = wizard.reverse_moves()
        return self.env["account.move"].browse(action["res_id"])

    def test_reverse_out_refund(self):
        """Reversing a customer credit note creates a customer invoice."""
        reverse = self._reverse(self.out_refund)

        self.assertEqual(reverse.move_type, "out_invoice")
        self.assertEqual(reverse.reversed_entry_id, self.out_refund)
        self.assertEqual(reverse.state, "draft")
        self.assertEqual(reverse.amount_total, self.out_refund.amount_total)
        self.assertEqual(reverse.partner_id, self.out_refund.partner_id)

    def test_reverse_in_refund(self):
        """Reversing a vendor credit note creates a vendor bill."""
        reverse = self._reverse(self.in_refund)

        self.assertEqual(reverse.move_type, "in_invoice")
        self.assertEqual(reverse.reversed_entry_id, self.in_refund)
        self.assertEqual(reverse.amount_total, self.in_refund.amount_total)

    def test_reverse_out_refund_with_cancel(self):
        """The full refund method still produces a linked invoice."""
        reverse = self._reverse(self.out_refund, refund_method="cancel")

        self.assertEqual(reverse.move_type, "out_invoice")
        self.assertEqual(reverse.reversed_entry_id, self.out_refund)
        self.assertEqual(reverse.state, "posted")

    def test_reverse_out_refund_tax_lines(self):
        """The new invoice uses the invoice side of the tax repartition."""
        reverse = self._reverse(self.out_refund)

        tax_lines = reverse.line_ids.filtered("tax_line_id")
        self.assertTrue(tax_lines)
        self.assertTrue(
            all(line.tax_repartition_line_id.invoice_tax_id for line in tax_lines)
        )
        self.assertFalse(
            any(line.tax_repartition_line_id.refund_tax_id for line in tax_lines)
        )
        self.assertAlmostEqual(sum(reverse.line_ids.mapped("balance")), 0.0)

    def test_reversed_entry_id_in_invoice_form(self):
        """The link to the reversed credit note is shown on the invoice."""
        view = self.env.ref("account_invoice_refund_reversal.view_move_form")
        field = etree.fromstring(view.arch).xpath("//field[@name='reversed_entry_id']")[
            0
        ]
        self.assertIn("out_invoice", field.get("attrs"))
        self.assertIn("in_invoice", field.get("attrs"))

    def test_reverse_invoice_unchanged(self):
        """Reversing a regular invoice still creates a refund."""
        invoice = self.init_invoice("out_invoice", products=self.product_a, post=True)

        reverse = self._reverse(invoice)

        self.assertEqual(reverse.move_type, "out_refund")
        self.assertEqual(reverse.reversed_entry_id, invoice)
