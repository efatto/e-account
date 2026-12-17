# Copyright 2022 Sergio Corato <https://github.com/sergiocorato>
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo.fields import Command
from odoo.tests import TransactionCase


class TestMailNoteNoUserRecipients(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.record = cls.env["res.partner"].create({"name": "Followed record"})
        cls.customer = cls.env["res.partner"].create(
            {"name": "Customer contact", "email": "customer@example.com"}
        )
        cls.internal_user = cls.env["res.users"].create(
            {
                "name": "Internal follower",
                "login": "internal_follower",
                "email": "internal@example.com",
                "groups_id": [Command.set([cls.env.ref("base.group_user").id])],
            }
        )
        cls.portal_user = cls.env["res.users"].create(
            {
                "name": "Portal follower",
                "login": "portal_follower",
                "email": "portal@example.com",
                "groups_id": [Command.set([cls.env.ref("base.group_portal").id])],
            }
        )
        cls.followers = cls.customer | cls.internal_user.partner_id
        cls.recipients = cls.followers | cls.portal_user.partner_id
        cls.record.message_subscribe(partner_ids=cls.recipients.ids)

    def _send_from_composer(self, subtype):
        composer = self.env["mail.compose.message"].create(
            {
                "model": self.record._name,
                "res_ids": str(self.record.ids),
                "composition_mode": "comment",
                "partner_ids": [Command.set(self.recipients.ids)],
                "subject": "Test",
                "body": "<p>Test</p>",
                "subtype_id": subtype.id,
            }
        )
        _mails, message = composer._action_send_mail()
        return message.notification_ids.filtered(
            lambda notification: notification.notification_type == "email"
        )

    def test_note_not_sent_to_partner_without_user(self):
        """A chatter note skips the recipients without an Odoo user."""
        notifications = self._send_from_composer(self.env.ref("mail.mt_note"))
        self.assertEqual(
            notifications.res_partner_id,
            self.internal_user.partner_id | self.portal_user.partner_id,
        )

    def test_comment_sent_to_partner_without_user(self):
        """A chatter comment still reaches every selected recipient."""
        notifications = self._send_from_composer(self.env.ref("mail.mt_comment"))
        self.assertEqual(notifications.res_partner_id, self.recipients)

    def test_notification_sent_to_partner_without_user(self):
        """A deliberate notification still reaches a partner without a user.

        ``message_notify`` defaults to the note subtype (assignation, calendar
        invitation), which must not be filtered as a chatter note.
        """
        message = self.record.message_notify(
            subject="Invitation",
            body="<p>Invitation</p>",
            partner_ids=self.customer.ids,
        )
        notifications = message.notification_ids.filtered(
            lambda notification: notification.notification_type == "email"
        )
        self.assertEqual(notifications.res_partner_id, self.customer)
