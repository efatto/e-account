# Copyright 2022 Sergio Corato <https://github.com/sergiocorato>
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo import models


class MailThread(models.AbstractModel):
    _inherit = "mail.thread"

    def _notify_get_recipients(self, message, msg_vals, **kwargs):
        """Keep internal notes on recipients owning an Odoo user.

        A note posted from the chatter is sent with ``message_type='comment'``
        and with the followers as explicit partners, which bypasses the filter
        core applies to the followers of an internal subtype. Every comment
        message with the note subtype is filtered the same way, the chatter
        composer being the usual source.

        ``message_notify`` also defaults to the note subtype but is a deliberate
        notification to the given partners (assignation, calendar invitation),
        so it is left untouched.
        """
        recipients = super()._notify_get_recipients(message, msg_vals, **kwargs)
        msg_sudo = message.sudo()
        message_type = (
            msg_vals.get("message_type") if msg_vals else msg_sudo.message_type
        )
        if message_type != "comment":
            return recipients
        subtype_id = msg_vals.get("subtype_id") if msg_vals else msg_sudo.subtype_id.id
        if subtype_id == self.env.ref("mail.mt_note").id:
            recipients = [recipient for recipient in recipients if recipient.get("uid")]
        return recipients
