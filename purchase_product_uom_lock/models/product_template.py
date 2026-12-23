# Copyright 2026 Sergio Corato <https://github.com/sergiocorato>
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
from odoo import _, models
from odoo.exceptions import UserError


class ProductTemplate(models.Model):
    _inherit = "product.template"

    def _check_uom_lock(self):
        self.ensure_one()
        document = self._get_purchase_uom_lock_document()
        if document:
            raise UserError(
                _(
                    "The unit of measure of product %(product)s cannot be "
                    "changed: the product is already used in the purchase "
                    "document %(document)s. Archive this product and create "
                    "a new one.",
                    product=self.display_name,
                    document=document.display_name,
                )
            )
        return super()._check_uom_lock()

    def _get_purchase_uom_lock_document(self):
        """Return the first purchase document using the product, if any.

        Lines keep their own unit of measure, so the category change would leave
        them incompatible with the product: Odoo rejects them later, when a new
        line is created for the product (e.g. billing a purchase order).

        The searches run with sudo so that changing a product does not depend on
        the purchase access rights of the user; the document name in the error is
        shown on purpose, it is the information the user needs. The sale check
        runs through super() in sale_product_uom_lock: keep the two checks in
        sync.
        """
        self.ensure_one()
        product_ids = self.with_context(active_test=False).product_variant_ids.ids
        line = (
            self.env["purchase.order.line"]
            .sudo()
            .search(
                [
                    ("product_id", "in", product_ids),
                    ("state", "!=", "cancel"),
                ],
                limit=1,
            )
        )
        if line:
            return line.order_id
        line = (
            self.env["account.move.line"]
            .sudo()
            .search(
                [
                    ("product_id", "in", product_ids),
                    ("parent_state", "!=", "cancel"),
                    ("move_id.move_type", "in", ("in_invoice", "in_refund")),
                ],
                limit=1,
            )
        )
        return line.move_id
