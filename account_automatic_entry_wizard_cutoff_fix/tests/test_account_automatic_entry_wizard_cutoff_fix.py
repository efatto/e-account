from odoo import Command, fields
from odoo.tests import tagged

from odoo.addons.account.tests.common import AccountTestInvoicingCommon


@tagged("post_install", "-at_install")
class TestAutomaticEntryWizardCutoffFix(AccountTestInvoicingCommon):
    def test_period_change_line_date_differs_from_move_date(self):
        """The accrual entries are dated according to the selected lines' dates
        used to build the wizard's move values; recomputing that date after the
        entries are posted must not make the accrual entry unfindable.
        """
        self.company_data["company"].expense_accrual_account_id = self.env[
            "account.account"
        ].create(
            {
                "name": "Expense Accrual Account",
                "code": "113290",
                "account_type": "asset_prepayments",
                "reconcile": True,
            }
        )
        move = self.env["account.move"].create(
            {
                "journal_id": self.company_data["default_journal_misc"].id,
                "date": "2019-01-15",
                "line_ids": [
                    Command.create(
                        {
                            "account_id": self.company_data[
                                "default_account_expense"
                            ].id,
                            "debit": 100.0,
                        }
                    ),
                    Command.create(
                        {
                            "account_id": self.company_data[
                                "default_account_payable"
                            ].id,
                            "credit": 100.0,
                        }
                    ),
                ],
            }
        )
        move.action_post()
        expense_line = move.line_ids.filtered(
            lambda line: line.account_id == self.company_data["default_account_expense"]
        )
        # `account.move.line.date` is a stored related field without an inverse,
        # so `write()` changes only the line's stored date and leaves
        # `move_id.date` untouched. This reproduces the stale line date left by
        # a migration or data fix; it cannot be produced through the UI, where
        # the field is readonly. Do not change `move.date` afterwards: it would
        # recompute the line date.
        expense_line.write({"date": fields.Date.to_date("2019-02-15")})
        self.assertEqual(expense_line.date, fields.Date.to_date("2019-02-15"))
        self.assertEqual(expense_line.move_id.date, fields.Date.to_date("2019-01-15"))

        wizard = (
            self.env["account.automatic.entry.wizard"]
            .with_context(
                active_model="account.move.line",
                active_ids=expense_line.ids,
            )
            .create(
                {
                    "action": "change_period",
                    "date": "2019-05-01",
                    "journal_id": self.company_data["default_journal_misc"].id,
                }
            )
        )

        created_moves = self.env["account.move"].browse(
            wizard.do_action()["domain"][0][2]
        )
        self.assertRecordValues(
            created_moves,
            [
                {"date": fields.Date.to_date("2019-05-01")},
                {"date": fields.Date.to_date("2019-02-28")},
            ],
        )
        accrual_lines = created_moves.line_ids.filtered(
            lambda line: line.account_id
            == self.company_data["company"].expense_accrual_account_id
        )
        self.assertTrue(accrual_lines)
        self.assertTrue(all(accrual_lines.mapped("reconciled")))
