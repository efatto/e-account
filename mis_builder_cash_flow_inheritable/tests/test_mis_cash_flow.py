# Copyright 2026 Sergio Corato <https://github.com/sergiocorato>
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo import Command, fields
from odoo.tests import TransactionCase, tagged
from odoo.tools import mute_logger


@tagged("post_install", "-at_install")
class TestMisCashFlow(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.company = cls.env.company
        cls.account = cls.env["account.account"].create(
            {
                "name": "Cash flow account",
                "code": "TESTCFI",
                "account_type": "asset_cash",
                "company_ids": [Command.set([cls.company.id])],
            }
        )
        cls.forecast_line = cls.env["mis.cash_flow.forecast_line"].create(
            {
                "name": "Forecast test",
                "date": fields.Date.today(),
                "account_id": cls.account.id,
                "balance": 100.0,
                "company_id": cls.company.id,
            }
        )

    def test_cash_flow_parent_state_column(self):
        line = self.env["mis.cash_flow"].browse(self.forecast_line.id)
        self.assertEqual(line.line_type, "forecast_line")
        self.assertEqual(line.parent_state, "posted")
        values = line.read(["parent_state"])
        self.assertEqual(values[0]["parent_state"], "posted")

    def test_cash_flow_report_matrix(self):
        instance = self.env.ref("mis_builder_cash_flow.mis_instance_cash_flow")
        # Style names are not loaded in the minimal test fixture.
        with mute_logger("odoo.addons.mis_builder.models.kpimatrix"):
            matrix = instance._compute_matrix()
        row = next(row for row in matrix.iter_rows() if row.kpi.name == "in_forecast")
        self.assertTrue(any(cell and cell.val for cell in row.iter_cells()))
