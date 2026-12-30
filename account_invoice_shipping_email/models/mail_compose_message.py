from odoo import fields, models


class MailComposeMessage(models.TransientModel):
    _inherit = "mail.compose.message"

    def _action_send_mail(self, auto_commit=False):
        if self._context.get("mark_shipping_email_as_sent"):
            for wizard in self:
                if wizard.model != "account.move":
                    continue
                res_ids = wizard._evaluate_res_ids()
                if res_ids:
                    wizard.env["account.move"].browse(res_ids).write(
                        {
                            "shipping_email_state": "sent",
                            "shipping_email_date": fields.Datetime.now(),
                        }
                    )
        return super()._action_send_mail(auto_commit=auto_commit)
