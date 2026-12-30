# Copyright 2026 Sergio Corato <https://github.com/sergiocorato>
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo import Command
from odoo.tests import TransactionCase


class TestAccountMoveLineUsability(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.journal = cls.env["account.journal"].create(
            {"name": "Misc journal", "code": "ZZT", "type": "general"}
        )
        cls.expense_account = cls.env["account.account"].create(
            {
                "name": "Test expense",
                "code": "ZZTEXP",
                "account_type": "expense",
            }
        )
        cls.payable_account = cls.env["account.account"].create(
            {
                "name": "Test payable",
                "code": "ZZTPAY",
                "account_type": "liability_payable",
            }
        )

    def test_date_filter_fields_are_readable(self):
        move = self.env["account.move"].create(
            {
                "move_type": "entry",
                "journal_id": self.journal.id,
                "line_ids": [
                    Command.create(
                        {
                            "account_id": self.expense_account.id,
                            "debit": 10.0,
                            "credit": 0.0,
                            "name": "Expense line",
                        }
                    ),
                    Command.create(
                        {
                            "account_id": self.payable_account.id,
                            "debit": 0.0,
                            "credit": 10.0,
                            "name": "Payable line",
                        }
                    ),
                ],
            }
        )
        values = move.line_ids.read(["date_from", "date_to"])
        for value in values:
            self.assertFalse(value["date_from"])
            self.assertFalse(value["date_to"])
