# Copyright 2026 Sergio Corato <https://github.com/sergiocorato>
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo import Command
from odoo.tests import TransactionCase
from odoo.tools import mute_logger


class TestShippingEmail(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.partner = cls.env["res.partner"].create({"name": "Shipping customer"})
        cls.journal = cls.env["account.journal"].create(
            {"name": "Misc journal test", "code": "ZZM", "type": "general"}
        )
        cls.expense_account = cls.env["account.account"].create(
            {
                "name": "Expense test",
                "code": "ZZMEXP",
                "account_type": "expense",
            }
        )
        cls.payable_account = cls.env["account.account"].create(
            {
                "name": "Payable test",
                "code": "ZZMPAY",
                "account_type": "liability_payable",
            }
        )
        cls.move = cls.env["account.move"].create(
            {
                "move_type": "entry",
                "journal_id": cls.journal.id,
                "partner_id": cls.partner.id,
                "line_ids": [
                    Command.create(
                        {
                            "name": "Shipping expense",
                            "account_id": cls.expense_account.id,
                            "debit": 100.0,
                            "credit": 0.0,
                        }
                    ),
                    Command.create(
                        {
                            "name": "Shipping payable",
                            "account_id": cls.payable_account.id,
                            "debit": 0.0,
                            "credit": 100.0,
                        }
                    ),
                ],
            }
        )

    def _new_mails(self, mails_before):
        return (
            self.env["mail.mail"].search(
                [("model", "=", "account.move"), ("res_id", "=", self.move.id)]
            )
            - mails_before
        )

    def test_send_shipping_email_from_action(self):
        action = self.move.action_send_shipping_email()
        self.assertNotIn("default_res_id", action["context"])
        self.assertEqual(action["context"]["default_res_ids"], self.move.ids)
        composer = (
            self.env["mail.compose.message"]
            .with_context(**action["context"])
            .create(
                {
                    "subject": "Shipping ready",
                    "body": "<p>Shipping ready</p>",
                    "partner_ids": [Command.set([self.partner.id])],
                }
            )
        )
        self.assertEqual(composer.model, "account.move")
        with mute_logger("odoo.addons.mail.models.mail_mail"):
            composer.action_send_mail()
        self.assertEqual(self.move.shipping_email_state, "sent")
        self.assertTrue(self.move.shipping_email_date)

    def test_notify_email_hides_button_access(self):
        user = (
            self.env["res.users"]
            .with_context(no_reset_password=True)
            .create(
                {
                    "name": "Shipping recipient",
                    "login": "shipping_recipient",
                    "email": "shipping.recipient@example.com",
                    "groups_id": [Command.set([self.env.ref("base.group_user").id])],
                }
            )
        )
        action = self.move.action_send_shipping_email()
        mails_before = self.env["mail.mail"].search(
            [("model", "=", "account.move"), ("res_id", "=", self.move.id)]
        )
        composer = (
            self.env["mail.compose.message"]
            .with_context(**action["context"], **{"mail_notify_force_send": False})
            .create(
                {
                    "subject": "Shipping ready",
                    "body": "<p>Shipping ready</p>",
                    "partner_ids": [Command.set([user.partner_id.id])],
                }
            )
        )
        with mute_logger("odoo.addons.mail.models.mail_mail"):
            composer.action_send_mail()
        mails = self._new_mails(mails_before)
        self.assertTrue(mails)
        self.assertNotIn("/mail/view", " ".join(mails.mapped("body_html")))
        mails_before = self.env["mail.mail"].search(
            [("model", "=", "account.move"), ("res_id", "=", self.move.id)]
        )
        composer = (
            self.env["mail.compose.message"]
            .with_context(
                default_model="account.move",
                default_res_ids=self.move.ids,
                mail_notify_force_send=False,
            )
            .create(
                {
                    "subject": "Shipping ready",
                    "body": "<p>Shipping ready</p>",
                    "partner_ids": [Command.set([user.partner_id.id])],
                }
            )
        )
        with mute_logger("odoo.addons.mail.models.mail_mail"):
            composer.action_send_mail()
        mails = self._new_mails(mails_before)
        self.assertTrue(mails)
        self.assertIn("/mail/view", " ".join(mails.mapped("body_html")))
