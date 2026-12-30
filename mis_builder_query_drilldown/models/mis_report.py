from odoo import fields, models
from odoo.exceptions import UserError
from odoo.tools.safe_eval import datetime as safe_datetime
from odoo.tools.safe_eval import dateutil as safe_dateutil
from odoo.tools.safe_eval import safe_eval
from odoo.tools.safe_eval import time as safe_time

from odoo.addons.mis_builder.models.expression_evaluator import ExpressionEvaluator
from odoo.addons.mis_builder.models.mis_report import _utc_midnight


class MisReportKpi(models.Model):
    _inherit = "mis.report.kpi"

    query_id = fields.Many2one("mis.report.query", string="Linked Query")


class MisQueryExpressionEvaluator(ExpressionEvaluator):
    def eval_expressions(self, expressions, locals_dict):
        vals, drilldown_args, name_error = super().eval_expressions(
            expressions, locals_dict
        )
        drilldown_args = list(drilldown_args)
        for index, expression in enumerate(expressions):
            if not expression or not expression.kpi_id.query_id:
                continue
            query = expression.kpi_id.query_id.sudo()
            env = expression.env
            eval_context = {
                "env": env,
                "time": safe_time,
                "datetime": safe_datetime,
                "dateutil": safe_dateutil,
                "uid": env.uid,
                "context": env.context,
            }
            domain = query.domain and safe_eval(query.domain, eval_context) or []
            drilldown_args[index] = {
                "domain": domain,
                "model": query.model_id.model,
                "date_field": query.date_field.name,
                "query_id": query.id,
            }
        return vals, drilldown_args, name_error


class MisReportInstance(models.Model):
    _inherit = "mis.report.instance"

    def _add_column_move_lines(self, aep, kpi_matrix, period, label, description):
        # Core _add_column_move_lines instantiates ExpressionEvaluator directly;
        # reproduce it with MisQueryExpressionEvaluator to keep query drilldown
        # and compute the period only once.
        if not period.date_from or not period.date_to:
            raise UserError(
                self.env._(
                    "Column %s with move lines source must have from/to dates.",
                    period.name,
                )
            )
        expression_evaluator = MisQueryExpressionEvaluator(
            aep,
            period.date_from,
            period.date_to,
            period._get_additional_move_line_filter(),
            period.source_aml_model_name,
        )
        return self.report_id._declare_and_compute_period(
            expression_evaluator,
            kpi_matrix,
            period.id,
            label,
            description,
            period.subkpi_ids,
            period._get_additional_query_filter,
            no_auto_expand_accounts=self.no_auto_expand_accounts,
        )

    def drilldown(self, arg):
        self.ensure_one()
        period_id = arg.get("period_id")
        domain = arg.get("domain", False)
        model = arg.get("model", False)
        date_field = arg.get("date_field", False)
        if period_id and date_field and model and isinstance(domain, list):
            period = self.env["mis.report.instance.period"].browse(period_id)
            domain = list(domain)
            query_id = arg.get("query_id")
            if query_id:
                query = self.env["mis.report.query"].sudo().browse(query_id)
                domain.extend(period._get_additional_query_filter(query))
            field = self.env[model]._fields.get(date_field)
            if field and field.type == "datetime":
                tz = str(self.env["ir.fields.converter"]._input_tz())
                domain.extend(
                    [
                        (date_field, ">=", _utc_midnight(period.date_from, tz)),
                        (
                            date_field,
                            "<",
                            _utc_midnight(period.date_to, tz, add_day=1),
                        ),
                    ]
                )
            else:
                domain.extend(
                    [
                        (date_field, ">=", period.date_from),
                        (date_field, "<=", period.date_to),
                    ]
                )
            return {
                "name": f"{model} - {period.name}",
                "domain": domain,
                "type": "ir.actions.act_window",
                "res_model": model,
                "views": [[False, "list"], [False, "form"]],
                "view_mode": "list",
                "target": "current",
            }
        return super().drilldown(arg)
