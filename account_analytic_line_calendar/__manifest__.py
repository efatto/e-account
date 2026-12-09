# Copyright 2023 Sergio Corato <https://github.com/sergiocorato>
# License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl.html).
{
    "name": "Add calendar view to analytic line",
    "version": "18.0.1.0.2",
    "category": "Localisation",
    "author": "Sergio Corato",
    "website": "https://github.com/efatto/e-account",
    "license": "AGPL-3",
    "depends": [
        "hr_timesheet",
        "project_timesheet_time_control",
    ],
    "data": [
        "views/hr_timesheet_view.xml",
    ],
    "assets": {
        "web.assets_backend": [
            "account_analytic_line_calendar/static/src/js/analytic_line_calendar.esm.js",
            "account_analytic_line_calendar/static/src/xml/analytic_line_calendar.xml",
        ],
    },
    "installable": True,
}
