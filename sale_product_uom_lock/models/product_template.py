# Copyright 2026 Sergio Corato <https://github.com/sergiocorato>
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
from odoo import _, models
from odoo.exceptions import UserError


class ProductTemplate(models.Model):
    _inherit = "product.template"

    def write(self, vals):
        if vals.get("uom_id"):
            new_uom = self.env["uom.uom"].browse(vals["uom_id"])
            for template in self.filtered(
                lambda t: t.uom_id.category_id != new_uom.category_id
            ):
                template._check_uom_lock()
        return super().write(vals)

    def _check_uom_lock(self):
        """Check whether the product is used in a sale document.

        Modules adding other documents extend this hook and call super().
        """
        self.ensure_one()
        document = self._get_sale_uom_lock_document()
        if document:
            raise UserError(
                _(
                    "The unit of measure of product %(product)s cannot be "
                    "changed: the product is already used in the sale "
                    "document %(document)s. Archive this product and create "
                    "a new one.",
                    product=self.display_name,
                    document=document.display_name,
                )
            )

    def _get_sale_uom_lock_document(self):
        """Return the first sale document using the product, if any.

        Lines keep their own unit of measure, so the category change would leave
        them incompatible with the product: Odoo rejects them later, when a new
        line is created for the product (e.g. invoicing a sale order).

        The searches run with sudo so that changing a product does not depend on
        the sale access rights of the user; the document name in the error is
        shown on purpose, it is the information the user needs. Other modules
        extend the check through _check_uom_lock: keep the checks in sync.
        """
        self.ensure_one()
        product_ids = self.with_context(active_test=False).product_variant_ids.ids
        line = (
            self.env["sale.order.line"]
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
                    ("move_id.move_type", "in", ("out_invoice", "out_refund")),
                ],
                limit=1,
            )
        )
        return line.move_id
