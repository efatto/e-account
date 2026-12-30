# Copyright 2026 Sergio Corato <https://github.com/sergiocorato>
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo import Command
from odoo.tests import TransactionCase


class TestDeliveryNoteCreate(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.partner = cls.env["res.partner"].create({"name": "DN customer"})
        cls.product = cls.env["product.product"].create(
            {"name": "DN product", "type": "consu", "is_storable": True}
        )
        cls.stock_location = cls.env.ref("stock.stock_location_stock")
        cls.customer_location = cls.env.ref("stock.stock_location_customers")
        cls.picking_type = cls.env.ref("stock.picking_type_out")

    def _validate_picking_with_package(self):
        appearance = self.env["stock.picking.goods.appearance"].create(
            {"name": "Test box"}
        )
        package = self.env["stock.quant.package"].create(
            {
                "name": "PACK-DN-TEST",
                "dimensions": "10x20x30",
                "goods_appearance_id": appearance.id,
            }
        )
        picking = self.env["stock.picking"].create(
            {
                "partner_id": self.partner.id,
                "picking_type_id": self.picking_type.id,
                "location_id": self.stock_location.id,
                "location_dest_id": self.customer_location.id,
                "move_ids": [
                    Command.create(
                        {
                            "name": "DN move",
                            "product_id": self.product.id,
                            "product_uom_qty": 1.0,
                            "product_uom": self.product.uom_id.id,
                            "location_id": self.stock_location.id,
                            "location_dest_id": self.customer_location.id,
                        }
                    )
                ],
            }
        )
        picking.action_confirm()
        self.env["stock.quant"]._update_available_quantity(
            self.product, self.stock_location, 1.0
        )
        picking.action_assign()
        picking.move_ids.quantity = 1.0
        picking.button_validate()
        picking.write({"stock_package_ids": [Command.set(package.ids)]})
        self.assertEqual(picking.state, "done")
        return picking

    def test_confirm_with_package_dimensions(self):
        picking = self._validate_picking_with_package()
        wizard = (
            self.env["stock.delivery.note.create.wizard"]
            .with_context(active_ids=picking.ids)
            .create({"partner_shipping_id": self.partner.id})
        )
        wizard.confirm()
        self.assertTrue(picking.delivery_note_id)
        self.assertEqual(picking.delivery_note_id.goods_appearance_id.name, "Test box")
        self.assertIn("10x20x30", picking.delivery_note_id.dimension)
