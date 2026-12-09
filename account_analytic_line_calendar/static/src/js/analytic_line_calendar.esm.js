/* Copyright 2023 Sergio Corato <https://github.com/sergiocorato>
 * License AGPL-3.0 or later (http://www.gnu.org/licenses/agpl.html). */

import {CalendarCommonRenderer} from "@web/views/calendar/calendar_common/calendar_common_renderer";
import {CalendarRenderer} from "@web/views/calendar/calendar_renderer";
import {calendarView} from "@web/views/calendar/calendar_view";
import {registry} from "@web/core/registry";

export class AnalyticLineCalendarCommonRenderer extends CalendarCommonRenderer {
    static eventTemplate =
        "account_analytic_line_calendar.CalendarCommonRenderer.event";
}

export class AnalyticLineCalendarRenderer extends CalendarRenderer {
    static components = {
        ...CalendarRenderer.components,
        day: AnalyticLineCalendarCommonRenderer,
        week: AnalyticLineCalendarCommonRenderer,
        month: AnalyticLineCalendarCommonRenderer,
    };
}

// A dedicated view type lets only the timesheet calendar replace the event
// template: patching CalendarCommonRenderer would change every calendar view.
registry.category("views").add("account_analytic_line_calendar", {
    ...calendarView,
    Renderer: AnalyticLineCalendarRenderer,
});
