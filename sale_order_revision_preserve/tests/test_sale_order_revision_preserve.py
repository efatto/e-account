# Copyright 2013 Agile Business Group sagl (<http://www.agilebg.com>)
# Copyright 2016 Serpent Consulting Services Pvt. Ltd.
# Copyright 2018 Dreambits Technologies Pvt. Ltd. (<http://dreambits.in>)
# Copyright 2021 Sergio Corato <https://github.com/sergiocorato>
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo.addons.base.tests.common import BaseCommon


class TestSaleOrderRevisionPreserve(BaseCommon):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.sale_order_model = cls.env["sale.order"]
        cls.partner_id = cls.env.ref("base.res_partner_2").id
        cls.product_id1 = cls.env.ref("product.product_product_1").id
        cls.product_id2 = cls.env.ref("product.product_product_2").id

    def _create_sale_order(self):
        # Creating a sale order
        new_sale = self.sale_order_model.create(
            {
                "partner_id": self.partner_id,
                "order_line": [
                    (0, 0, {"product_id": self.product_id1, "product_uom_qty": "15.0"})
                ],
            }
        )
        return new_sale

    @staticmethod
    def _revision_sale_order(sale_order):
        # Cancel the sale order
        sale_order.action_cancel()
        # Create a new revision
        return sale_order.create_revision()

    def test_order_revision(self):
        """Check revision process"""
        # Create a Sale Order
        sale_order_1 = self._create_sale_order()

        # Create a revision of the Sale Order
        self._revision_sale_order(sale_order_1)

        # Check the previous revision of the sale order
        revision_1 = sale_order_1.old_revision_ids[0]
        self.assertEqual(revision_1.state, "cancel")
        self.assertFalse(revision_1.active)

        # Check the current revision of the sale order
        self.assertEqual(revision_1.name, sale_order_1.unrevisioned_name)
        self.assertEqual(sale_order_1.state, "draft")
        self.assertTrue(sale_order_1.active)
        self.assertEqual(sale_order_1.old_revision_ids, revision_1)
        self.assertEqual(sale_order_1.revision_number, 0)
        self.assertEqual(sale_order_1.name.endswith("-01"), True)
        self.assertEqual(sale_order_1.has_old_revisions, True)

        # Create a new revision of the Sale Order
        self._revision_sale_order(sale_order_1)
        revision_2 = sale_order_1.old_revision_ids - revision_1

        # Check the previous revision of the sale order
        self.assertEqual(revision_1.state, "cancel")
        self.assertFalse(revision_1.active)

        # Check the current revision of the sale order
        self.assertEqual(revision_2.unrevisioned_name, sale_order_1.unrevisioned_name)
        self.assertEqual(revision_2.current_revision_id, sale_order_1)
        self.assertEqual(revision_2.state, "cancel")
        self.assertFalse(revision_2.active)
        self.assertEqual(sale_order_1.old_revision_ids, revision_2 + revision_1)
        self.assertEqual(revision_2.revision_number, 2)
        self.assertEqual(revision_2.name.endswith("-01"), True)
        self.assertEqual(sale_order_1.has_old_revisions, True)

    def test_simple_copy(self):
        """Check copy process"""
        # Create a Sale Order
        sale_order_2 = self._create_sale_order()
        # Check the 'Order Reference' of the Sale Order
        self.assertEqual(sale_order_2.name, sale_order_2.unrevisioned_name)

        # Copy the Sale Order
        sale_order_3 = sale_order_2.copy()
        # Check the 'Order Reference' of the copied Sale Order
        self.assertEqual(sale_order_3.name, sale_order_3.unrevisioned_name)

    def test_copy_multi_line_order(self):
        """Copying an order with more than one line must return all lines"""
        sale_order = self.sale_order_model.create(
            {
                "partner_id": self.partner_id,
                "order_line": [
                    (0, 0, {"product_id": self.product_id1, "product_uom_qty": 1.0}),
                    (0, 0, {"product_id": self.product_id2, "product_uom_qty": 2.0}),
                ],
            }
        )
        sale_order_copy = sale_order.copy()
        self.assertEqual(len(sale_order_copy.order_line), 2)
        self.assertEqual(
            sale_order_copy.order_line.product_id, sale_order.order_line.product_id
        )

    def test_create_revision_returns_action(self):
        """The create revision button opens the new revisions action"""
        sale_order = self._create_sale_order()
        sale_order.action_cancel()
        action = sale_order.create_revision()
        new_revision = sale_order.old_revision_ids
        self.assertEqual(len(new_revision), 1)
        self.assertEqual(action["type"], "ir.actions.act_window")
        self.assertEqual(action["res_model"], "sale.order")
        self.assertEqual(action["domain"], f"[('id', 'in', {new_revision.ids})]")

    def test_order_revision_preserves_purchase_price(self):
        """Revision keeps the cost of every line"""
        sale_order = self.sale_order_model.create(
            {
                "partner_id": self.partner_id,
                "order_line": [
                    (0, 0, {"product_id": self.product_id1, "product_uom_qty": 1.0}),
                    (0, 0, {"product_id": self.product_id2, "product_uom_qty": 2.0}),
                ],
            }
        )
        sale_order.order_line.write({"purchase_price": 7.0})
        sale_order.action_cancel()
        sale_order.create_revision()
        old_revision = sale_order.old_revision_ids
        self.assertEqual(len(old_revision.order_line), 2)
        self.assertEqual(set(old_revision.order_line.mapped("purchase_price")), {7.0})
