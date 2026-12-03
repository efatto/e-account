from odoo.tests.common import SavepointCase


class TestIntrastatInvoice(SavepointCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.env = cls.env(context=dict(cls.env.context, tracking_disable=True))
        intrastat_code = cls.env["report.intrastat.code"].create(
            {"name": "39172210", "type": "good"}
        )
        cls.product_italy = cls._create_product(
            "Product Italy", intrastat_code, cls.env.ref("base.it"), 1
        )
        cls.product_china = cls._create_product(
            "Product China", intrastat_code, cls.env.ref("base.cn"), 0.5
        )
        cls.move = cls.env["account.move"].create(
            {
                "move_type": "out_invoice",
                "partner_id": cls.env["res.partner"]
                .create({"name": "Intrastat Customer", "lang": "en_US"})
                .id,
                "invoice_date": "2024-01-01",
                "invoice_line_ids": [
                    (
                        0,
                        0,
                        {
                            "product_id": cls.product_italy.id,
                            "quantity": 3,
                            "price_unit": 100.0,
                        },
                    ),
                    (
                        0,
                        0,
                        {
                            "product_id": cls.product_china.id,
                            "quantity": 4,
                            "price_unit": 25.0,
                        },
                    ),
                ],
            }
        )

    @classmethod
    def _create_product(cls, name, intrastat_code, country, weight):
        return cls.env["product.product"].create(
            {
                "name": name,
                "type": "product",
                "weight": weight,
                "intrastat_code_id": intrastat_code.id,
                "intrastat_country_origin_id": country.id,
            }
        )

    def _get_line(self, product):
        return self.move.invoice_line_ids.filtered(
            lambda line: line.product_id == product
        )

    def test_intrastat_data_is_split_by_country_of_origin(self):
        symbol = self.move.currency_id.symbol
        self.move.action_insert_intrastat_data_invoice()
        self.assertIn(
            "HS CODE: 39172210 COUNTRY OF ORIGIN: Italy NET WEIGHT: 3.00 kg",
            self._get_line(self.product_italy).name,
        )
        self.assertIn(
            "HS CODE: 39172210 COUNTRY OF ORIGIN: China NET WEIGHT: 2.00 kg",
            self._get_line(self.product_china).name,
        )
        self.assertIn(f"TOT China: 2.00 kg | 100.00 {symbol}", self.move.narration)
        self.assertIn(f"TOT Italy: 3.00 kg | 300.00 {symbol}", self.move.narration)
        self.assertIn(f"GRAN TOT: 5.00 kg | 400.00 {symbol}", self.move.narration)

    def test_intrastat_data_is_inserted_once(self):
        self.move.action_insert_intrastat_data_invoice()
        self.move.action_insert_intrastat_data_invoice()
        self.assertEqual(self.move.narration.count("HS Codes:"), 1)
        self.assertEqual(self.move.narration.count("TOT China:"), 1)
        self.assertEqual(self.move.narration.count("39172210:"), 2)

    def test_intrastat_data_is_removed(self):
        self.move.action_insert_intrastat_data_invoice()
        self.move.action_remove_intrastat_data_invoice()
        self.assertNotIn("HS Codes:", self.move.narration)
        for line in self.move.invoice_line_ids:
            self.assertNotIn("HS CODE:", line.name)
