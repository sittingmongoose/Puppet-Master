# NUMRULE date-time self-test

Run `python3 scripts/pm_event_datetime_selftest.py --self-test` from the repository root.
It runs the [all-scope NUMRULE suite](../reports/event-authority-20261105/NUMRULE-ADOPTION.md),
including inventory admission, and prints a JSON report. Exit 0 means the suite passed,
exit 1 means it failed, and exit 2 indicates invalid usage.

The older `python3 scripts/pm_event_datetime.py --self-test` invocation runs the same
suite through the module's own entry point (T151, T200); any other argument, or none,
is a usage error that exits 2. Earlier it loaded the module and exited 0 without
running checks, because the retained Browser 2.0.0 recipe used the module's bytes for
custody; adding the entry point changes those bytes, so the recipe's evidence pins
need a refresh and the invocation no longer passes vacuously.
