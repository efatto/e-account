# Copyright 2026 Sergio Corato <https://github.com/sergiocorato>
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
from odoo import Command
from odoo.exceptions import UserError

from odoo.addons.account.tests.common import AccountTestInvoicingCommon


class TestPurchaseProductUomLock(AccountTestInvoicingCommon):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.uom_hour = cls.env.ref("uom.product_uom_hour")
        cls.vendor = cls.env["res.partner"].create(
            {
                "name": "Vendor",
                "supplier_rank": 1,
            }
        )
        cls.product = cls.env["product.product"].create(
            {
                "name": "Test component",
                "type": "consu",
                "uom_id": cls.uom_unit.id,
                "uom_po_id": cls.uom_unit.id,
            }
        )
        cls.order = cls.env["purchase.order"].create(
            {
                "partner_id": cls.vendor.id,
                "order_line": [
                    Command.create(
                        {
                            "product_id": cls.product.id,
                            "product_qty": 2.0,
                            "product_uom": cls.uom_unit.id,
                            "price_unit": 10.0,
                        }
                    )
                ],
            }
        )

    def _create_move(self, move_type, name):
        return self.env["account.move"].create(
            {
                "move_type": move_type,
                "name": name,
                "partner_id": self.vendor.id,
                "invoice_line_ids": [
                    Command.create(
                        {
                            "product_id": self.product.id,
                            "quantity": 1.0,
                            "price_unit": 10.0,
                        }
                    )
                ],
            }
        )

    def test_uom_category_change_blocked_by_order_line(self):
        with self.assertRaisesRegex(UserError, self.order.name):
            self.product.product_tmpl_id.uom_id = self.uom_hour
        with self.assertRaisesRegex(UserError, self.order.name):
            self.product.uom_id = self.uom_hour

    def test_uom_category_change_blocked_by_bill_line(self):
        self.order.button_cancel()
        move = self._create_move("in_invoice", "BILL/TEST/001")
        with self.assertRaisesRegex(UserError, move.display_name):
            self.product.uom_id = self.uom_hour

    def test_uom_category_change_blocked_by_refund_line(self):
        self.order.button_cancel()
        move = self._create_move("in_refund", "RBILL/TEST/001")
        with self.assertRaisesRegex(UserError, move.display_name):
            self.product.uom_id = self.uom_hour

    def test_uom_category_change_blocked_multi_record(self):
        unused = self.env["product.product"].create(
            {
                "name": "Unused component",
                "type": "consu",
                "uom_id": self.uom_unit.id,
                "uom_po_id": self.uom_unit.id,
            }
        )
        templates = unused.product_tmpl_id | self.product.product_tmpl_id
        with self.assertRaisesRegex(UserError, self.order.name):
            templates.write({"uom_id": self.uom_hour.id})
        self.assertEqual(unused.uom_id, self.uom_unit)

    def test_uom_category_change_blocked_on_archived_product(self):
        self.product.product_tmpl_id.active = False
        with self.assertRaisesRegex(UserError, self.order.name):
            self.product.product_tmpl_id.uom_id = self.uom_hour

    def test_uom_change_in_same_category_allowed(self):
        self.product.uom_id = self.uom_dozen
        self.assertEqual(self.order.order_line.product_uom, self.uom_unit)

    def test_uom_category_change_allowed_without_documents(self):
        self.order.button_cancel()
        self.product.uom_id = self.uom_hour

    def test_uom_category_change_allowed_on_unused_product(self):
        product = self.env["product.product"].create(
            {
                "name": "Unused component",
                "type": "consu",
                "uom_id": self.uom_unit.id,
                "uom_po_id": self.uom_unit.id,
            }
        )
        product.uom_id = self.uom_hour

    def test_sale_uom_lock_still_applies(self):
        product = self.env["product.product"].create(
            {
                "name": "Sold component",
                "type": "consu",
                "uom_id": self.uom_unit.id,
                "uom_po_id": self.uom_unit.id,
            }
        )
        sale_order = self.env["sale.order"].create(
            {
                "partner_id": self.partner_a.id,
                "order_line": [
                    Command.create(
                        {
                            "product_id": product.id,
                            "product_uom_qty": 1.0,
                            "price_unit": 10.0,
                        }
                    )
                ],
            }
        )
        with self.assertRaisesRegex(UserError, f"sale document {sale_order.name}"):
            product.uom_id = self.uom_hour
