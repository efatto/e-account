# Copyright 2023 Sergio Corato <https://github.com/sergiocorato>
# License AGPL-3.0 or later (https://www.gnu.org/licenses/agpl).
{
    "name": "MIS Builder cash flow make query inheritable",
    "version": "18.0.1.0.0",
    "category": "other",
    "author": "Sergio Corato",
    "website": "https://github.com/efatto/e-account",
    "license": "AGPL-3",
    "depends": [
        "mis_builder_cash_flow",
    ],
    "data": [
        "report/mis_cash_flow_views.xml",
        "views/cash_flow_line_views.xml",
    ],
    "installable": True,
}
