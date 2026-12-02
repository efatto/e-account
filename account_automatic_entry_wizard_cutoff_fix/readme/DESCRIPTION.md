This module fixes a crash in the cut-off action of the automatic entry
wizard.

When the stored date of an ``account.move.line`` differs from its move date
(for example after a migration or a data fix), the standard wizard recomputes
the accrual date after creating and posting the adjusting entries. The filter
can then return an empty recordset and ``do_action()`` raises:

```
ValueError: Expected singleton: account.move()
```

The module overrides ``_do_action_change_period`` to use the dates computed to
build the move values, before the entries are created, and to pair each source
move with its accrual entry.

The same fix is proposed upstream in
[odoo/odoo#306828](https://github.com/odoo/odoo/pull/306828). Remove this module
once the installed ``account`` version contains it.
