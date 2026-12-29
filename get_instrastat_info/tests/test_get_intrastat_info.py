# Copyright 2026 Sergio Corato <https://github.com/sergiocorato>
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl.html).

from odoo.tests import TransactionCase


class TestGetIntrastatInfo(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.info = cls.env["get.intrastat.info"]
        cls.code_1 = cls.env["report.intrastat.code"].create({"name": "HS1"})
        cls.code_2 = cls.env["report.intrastat.code"].create({"name": "HS2"})
        cls.country_it = cls.env.ref("base.it")
        cls.country_cn = cls.env.ref("base.cn")
        cls.product_it_1 = cls._create_product(
            "Italy HS1", cls.code_1, cls.country_it, 1.0
        )
        cls.product_cn_1 = cls._create_product(
            "China HS1", cls.code_1, cls.country_cn, 2.0
        )
        cls.product_it_2 = cls._create_product(
            "Italy HS2", cls.code_2, cls.country_it, 3.0
        )

    @classmethod
    def _create_product(cls, name, code, country, weight):
        return cls.env["product.product"].create(
            {
                "name": name,
                "type": "consu",
                "weight": weight,
                "intrastat_code_id": code.id,
                "intrastat_country_origin_id": country.id,
            }
        )

    def test_01_group_by_hs_and_country(self):
        intrastat_info = {}
        for product, qty, price in [
            (self.product_it_1, 1.0, 10.0),
            (self.product_cn_1, 2.0, 20.0),
            (self.product_it_2, 3.0, 30.0),
        ]:
            text, intrastat_info = self.info._get_info(
                product, qty, price, "en_US", intrastat_info
            )
            self.assertIn(f"HS CODE: {product.intrastat_code_id.name}", text)
        narration = self.info._get_narration(
            "en_US", self.env.company.currency_id, intrastat_info
        )
        self.assertIn("China", narration)
        self.assertIn("Italy", narration)
        self.assertIn("HS1: 4.00 kg | 20.00", narration)
        self.assertIn("HS2: 9.00 kg | 30.00", narration)
        self.assertIn("TOTAL China: 4.00 kg | 20.00", narration)
        self.assertIn("TOTAL Italy: 10.00 kg | 40.00", narration)
        self.assertIn("GRAND TOTAL: 14.00 kg | 60.00", narration)

    def test_02_single_country_no_grand_total(self):
        intrastat_info = {}
        _, intrastat_info = self.info._get_info(
            self.product_it_1, 1.0, 10.0, "en_US", intrastat_info
        )
        narration = self.info._get_narration(
            "en_US", self.env.company.currency_id, intrastat_info
        )
        self.assertIn("TOTAL Italy", narration)
        self.assertNotIn("GRAND TOTAL", narration)

    def test_03_none_argument(self):
        text, result = self.info._get_info(self.product_it_1, 1.0, 10.0, "en_US", None)
        self.assertIsInstance(result, dict)
        self.assertIn("HS CODE: HS1", text)
