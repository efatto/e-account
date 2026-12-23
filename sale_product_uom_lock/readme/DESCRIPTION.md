This module prevents changing the unit of measure category of a product that is
already used in sale documents (sale order lines and customer invoices or credit
notes).

Odoo checks the unit of measure of an invoice line against the product category
only when the line is written, so a change of the product unit of measure leaves
the existing lines incompatible with the product and the error shows up later,
when a new line is created for it (for instance when invoicing a sale order).
The check stops the change at the source, naming the sale document that already
uses the product.

A change of unit of measure inside the same category is still allowed: the
existing lines stay valid, because their unit of measure is convertible with the
new one.
