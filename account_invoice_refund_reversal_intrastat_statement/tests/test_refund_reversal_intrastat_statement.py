# Copyright 2026 Sergio Corato <https://github.com/sergiocorato>
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo import fields
from odoo.tests import tagged

from odoo.addons.account.tests.common import AccountTestInvoicingCommon


@tagged("post_install", "-at_install")
class TestRefundReversalIntrastatStatement(AccountTestInvoicingCommon):
    @classmethod
    def setUpClass(cls, chart_template_ref=None):
        super().setUpClass(chart_template_ref=chart_template_ref)
        cls.company = cls.company_data["company"]
        cls.company.partner_id.vat = "IT03339130126"
        cls.company.write(
            {
                "intrastat_custom_id": cls.env.ref("l10n_it_intrastat.014100").id,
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

    def _create_invoice(self, move_type, date):
        invoice = self.init_invoice(
            move_type, partner=self.partner_a, products=self.product_a
        )
        invoice.write(
            {
                "invoice_date": fields.Date.from_string(date),
                "date": fields.Date.from_string(date),
                "intrastat": True,
            }
        )
        invoice.action_post()
        return invoice

    def _reverse(self, move, date):
        wizard = (
            self.env["account.move.reversal"]
            .with_context(active_model="account.move", active_ids=move.ids)
            .create(
                {
                    "date": fields.Date.from_string(date),
                    "refund_method": "refund",
                }
            )
        )
        action = wizard.reverse_moves()
        return self.env["account.move"].browse(action["res_id"])

    def _reverse_credit_note(self, move_type, invoice_date, refund_date, date):
        invoice = self._create_invoice(move_type, invoice_date)
        refund = self._reverse(invoice, refund_date)
        refund.action_post()
        reverse_invoice = self._reverse(refund, date)
        reverse_invoice.action_post()
        return invoice, refund, reverse_invoice

    def _statement(self, date):
        date = fields.Date.from_string(date)
        return self.env["account.intrastat.statement"].create(
            {
                "period_number": date.month,
                "fiscalyear": date.year,
            }
        )

    def test_sale_reversal_in_same_period(self):
        invoice, refund, reverse_invoice = self._reverse_credit_note(
            "out_invoice", "2026-02-01", "2026-02-02", "2026-02-03"
        )
        statement = self._statement("2026-02-03")
        statement.compute_statement()

        reversal_line = statement.sale_section2_ids.filtered(
            lambda line: line.invoice_id == reverse_invoice
        )
        self.assertEqual(len(reversal_line), 1)
        self.assertEqual(reversal_line.sign_variation, "+")
        self.assertEqual(reversal_line.month, 2)
        self.assertEqual(reversal_line.year_id, 2026)
        self.assertEqual(
            reversal_line.amount_euro, int(round(reverse_invoice.amount_untaxed))
        )

        # The credit note of the same period is compensated against section 1.
        self.assertNotIn(refund, statement.sale_section2_ids.mapped("invoice_id"))
        self.assertEqual(sum(statement.sale_section1_ids.mapped("amount_euro")), 0)
        self.assertEqual(
            statement.sale_section2_ids.get_amount_euro(),
            int(round(reverse_invoice.amount_untaxed)),
        )
        self.assertTrue(statement.with_context(sale=True).generate_file_export())

    def test_sale_reversal_in_next_period(self):
        invoice, refund, reverse_invoice = self._reverse_credit_note(
            "out_invoice", "2025-12-01", "2026-01-02", "2026-02-01"
        )
        statement = self._statement("2026-02-01")
        statement.compute_statement()

        reversal_line = statement.sale_section2_ids.filtered(
            lambda line: line.invoice_id == reverse_invoice
        )
        self.assertEqual(len(reversal_line), 1)
        self.assertEqual(reversal_line.sign_variation, "+")
        self.assertEqual(reversal_line.month, 12)
        self.assertEqual(reversal_line.year_id, 2025)
        self.assertEqual(
            reversal_line.amount_euro, int(round(reverse_invoice.amount_untaxed))
        )
        self.assertFalse(statement.sale_section1_ids)

        # The credit note of the previous period is still a negative adjustment.
        statement = self._statement("2026-01-02")
        statement.compute_statement()
        refund_line = statement.sale_section2_ids.filtered(
            lambda line: line.invoice_id == refund
        )
        self.assertEqual(len(refund_line), 1)
        self.assertEqual(refund_line.sign_variation, "-")

    def test_sale_reversal_reference_month_original_invoice(self):
        """The reference month is the one of the original invoice."""
        invoice, refund, reverse_invoice = self._reverse_credit_note(
            "out_invoice", "2026-02-01", "2026-04-02", "2026-11-03"
        )
        statement = self._statement("2026-11-03")
        statement.compute_statement()

        reversal_line = statement.sale_section2_ids.filtered(
            lambda line: line.invoice_id == reverse_invoice
        )
        self.assertEqual(len(reversal_line), 1)
        self.assertEqual(reversal_line.month, 2)
        self.assertEqual(reversal_line.year_id, 2026)

    def test_reference_month_from_ref_without_reversed_entry(self):
        """The original invoice is found from the refund reference."""
        invoice = self._create_invoice("out_invoice", "2026-02-01")
        refund = self.env["account.move"].create(
            {
                "move_type": "out_refund",
                "partner_id": self.partner_a.id,
                "invoice_date": fields.Date.from_string("2026-04-02"),
                "date": fields.Date.from_string("2026-04-02"),
                "ref": "Reversal of: %s" % invoice.name,
                "intrastat": True,
                "invoice_line_ids": [
                    (
                        0,
                        0,
                        {
                            "product_id": self.product_a.id,
                            "quantity": 1,
                            "price_unit": 1000.0,
                            "tax_ids": [(6, 0, self.product_a.taxes_id.ids)],
                        },
                    )
                ],
            }
        )
        refund.action_post()
        self.assertFalse(refund.reversed_entry_id)

        reverse_invoice = self._reverse(refund, "2026-11-03")
        reverse_invoice.action_post()
        statement = self._statement("2026-11-03")
        statement.compute_statement()

        reversal_line = statement.sale_section2_ids.filtered(
            lambda line: line.invoice_id == reverse_invoice
        )
        self.assertEqual(len(reversal_line), 1)
        self.assertEqual(reversal_line.month, 2)
        self.assertEqual(reversal_line.year_id, 2026)

    def test_purchase_reversal_in_same_period(self):
        invoice, refund, reverse_invoice = self._reverse_credit_note(
            "in_invoice", "2026-02-01", "2026-02-02", "2026-02-03"
        )
        statement = self._statement("2026-02-03")
        statement.compute_statement()

        reversal_line = statement.purchase_section2_ids.filtered(
            lambda line: line.invoice_id == reverse_invoice
        )
        self.assertEqual(len(reversal_line), 1)
        self.assertEqual(reversal_line.sign_variation, "+")
        self.assertEqual(reversal_line.month, 2)
        self.assertEqual(reversal_line.year_id, 2026)
        self.assertEqual(
            reversal_line.amount_euro, int(round(reverse_invoice.amount_untaxed))
        )
        self.assertNotIn(refund, statement.purchase_section2_ids.mapped("invoice_id"))
        self.assertEqual(sum(statement.purchase_section1_ids.mapped("amount_euro")), 0)
        self.assertEqual(
            statement.purchase_section2_ids.get_amount_euro(),
            int(round(reverse_invoice.amount_untaxed)),
        )
