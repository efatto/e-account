This module prevents changing the unit of measure category of a product that is
already used in purchase documents (purchase order lines and vendor bills or
vendor refunds).

The module depends on `sale_product_uom_lock` and extends its product check, so
installing it also protects sale documents (sale orders and customer invoices)
with the same check.

Odoo checks the unit of measure of a bill line against the product category only
when the line is written, so a change of the product unit of measure leaves the
existing lines incompatible with the product and the error shows up later, when
a new line is created for it (for instance when billing a purchase order). The
check stops the change at the source, naming the purchase document that already
uses the product.

A change of unit of measure inside the same category is still allowed: the
existing lines stay valid, because their unit of measure is convertible with the
new one.
