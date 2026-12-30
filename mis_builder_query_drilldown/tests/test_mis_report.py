# Copyright 2026 Sergio Corato <https://github.com/sergiocorato>
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).

from odoo import Command
from odoo.tests import TransactionCase, tagged

from odoo.addons.mis_builder.models.mis_report import _utc_midnight


@tagged("post_install", "-at_install")
class TestMisReportQueryDrilldown(TransactionCase):
    @classmethod
    def setUpClass(cls):
        super().setUpClass()
        cls.partner = cls.env["res.partner"].create({"name": "Query partner"})
        partner_model = cls.env["ir.model"]._get("res.partner")
        id_field = cls.env["ir.model.fields"]._get("res.partner", "id")
        date_field = cls.env["ir.model.fields"]._get("res.partner", "create_date")
        cls.report = cls.env["mis.report"].create(
            {
                "name": "Query drilldown test",
                "query_ids": [
                    Command.create(
                        {
                            "name": "partner",
                            "model_id": partner_model.id,
                            "field_ids": [Command.set(id_field.ids)],
                            "date_field": date_field.id,
                            "domain": f"[('id', '=', {cls.partner.id})]",
                            "aggregate": "min",
                        }
                    )
                ],
            }
        )
        query = cls.report.query_ids[:1]
        cls.env["mis.report.kpi"].create(
            {
                "report_id": cls.report.id,
                "name": "partner_id_min",
                "description": "Partner ID min",
                "expression": "partner.id",
                "query_id": query.id,
            }
        )
        cls.env["mis.report.kpi"].create(
            {
                "report_id": cls.report.id,
                "name": "empty_kpi",
                "description": "Empty KPI",
            }
        )
        cls.instance = cls.env["mis.report.instance"].create(
            {
                "name": "Query drilldown instance",
                "report_id": cls.report.id,
                "period_ids": [
                    Command.create(
                        {
                            "name": "All",
                            "mode": "fix",
                            "manual_date_from": "2000-01-01",
                            "manual_date_to": "2100-12-31",
                        }
                    )
                ],
            }
        )

    def test_compute_matrix_with_query_kpi(self):
        matrix = self.instance._compute_matrix()
        row = next(
            row for row in matrix.iter_rows() if row.kpi.name == "partner_id_min"
        )
        cell = next(row.iter_cells())
        self.assertEqual(cell.val, self.partner.id)
        self.assertEqual(cell.drilldown_arg["model"], "res.partner")
        self.assertEqual(cell.drilldown_arg["date_field"], "create_date")
        self.assertEqual(cell.drilldown_arg["query_id"], self.report.query_ids.id)
        action = self.instance.drilldown(cell.drilldown_arg)
        self.assertEqual(action["res_model"], "res.partner")
        period = self.instance.period_ids[:1]
        tz = str(self.env["ir.fields.converter"]._input_tz())
        self.assertIn(
            ("create_date", ">=", _utc_midnight(period.date_from, tz)),
            action["domain"],
        )
        self.assertIn(
            ("create_date", "<", _utc_midnight(period.date_to, tz, add_day=1)),
            action["domain"],
        )

    def test_multi_subkpi_query_drilldown(self):
        report = self.env["mis.report"].create({"name": "Multi query report"})
        subkpi = self.env["mis.report.subkpi"].create(
            [
                {"name": "sk1", "description": "Sub 1", "report_id": report.id},
                {"name": "sk2", "description": "Sub 2", "report_id": report.id},
            ]
        )
        partner_model = self.env["ir.model"]._get("res.partner")
        id_field = self.env["ir.model.fields"]._get("res.partner", "id")
        date_field = self.env["ir.model.fields"]._get("res.partner", "create_date")
        query = self.env["mis.report.query"].create(
            {
                "name": "partner",
                "report_id": report.id,
                "model_id": partner_model.id,
                "field_ids": [Command.set(id_field.ids)],
                "date_field": date_field.id,
                "domain": f"[('id', '=', {self.partner.id})]",
                "aggregate": "min",
            }
        )
        self.env["mis.report.kpi"].create(
            {
                "report_id": report.id,
                "name": "partner_multi",
                "description": "Partner multi",
                "multi": True,
                "query_id": query.id,
                "expression_ids": [
                    Command.create({"name": "partner.id", "subkpi_id": subkpi[0].id}),
                    Command.create({"name": "partner.id", "subkpi_id": subkpi[1].id}),
                ],
            }
        )
        instance = self.env["mis.report.instance"].create(
            {
                "name": "Multi query instance",
                "report_id": report.id,
                "period_ids": [
                    Command.create(
                        {
                            "name": "All",
                            "mode": "fix",
                            "manual_date_from": "2000-01-01",
                            "manual_date_to": "2100-12-31",
                            "subkpi_ids": [Command.set(subkpi.ids)],
                        }
                    )
                ],
            }
        )
        matrix = instance._compute_matrix()
        row = next(row for row in matrix.iter_rows() if row.kpi.name == "partner_multi")
        cells = [cell for cell in row.iter_cells() if cell]
        self.assertEqual(len(cells), 2)
        for cell in cells:
            self.assertEqual(cell.val, self.partner.id)
            self.assertEqual(cell.drilldown_arg["model"], "res.partner")
