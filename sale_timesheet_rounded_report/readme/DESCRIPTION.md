This module makes the *Timesheets* report of an invoice and of a sale order print
the rounded quantity of each timesheet line, instead of its quantity.

The `sale_timesheet_rounded` module computes the *Quantity rounded* of each
timesheet line according to the rounding configured on its project, but the
report reads the timesheet quantity, so the printed time is the unrounded one.

With this module the invoice and sale order *Timesheets* reports print the
rounded quantity of each line and in the total. The other timesheet reports
(projects, tasks and timesheet lines) keep printing the quantity.

The printed value is the stored *Quantity rounded* of the line: it equals the
quantity unless the project applies a rounding or the value was edited by hand.
A line whose rounded quantity is 0 is printed with its quantity, as
`sale_timesheet_rounded` does when it computes the invoiced quantity.
