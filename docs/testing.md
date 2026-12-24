# Verification

An isolated MariaDB and Redis bench ran Frappe 15.35.0, ERPNext 15.22.2, Non Profit, HRMS, Accounting Custom, Relief Management and Custom PR. The app was installed during development and migrated after changes. The site used synthetic test records.

```sh
bench --site SITE run-tests --app custom_pr --skip-before-tests --skip-test-records
```

Ten tests passed. They exercise shared Donor creation and updates, direct and list access, state and relationship status rules, no grants, confidentiality, financial denial, representative defaults, historical snapshots, a two-project interest, task closure, grouped currencies, migration preview and rerun, 11 Number Cards and 30 report entry points.

The Accounting Custom unittest suite passed 94 tests after migration with HRMS. The isolated runner restored the database connection after each test because some tests replace frappe.local.db with a mock. Relief Management's native runner discovered zero tests.

Before production, test the final commit on a fresh installation and a restored copy. Review shares, user permissions, role combinations, notes, legacy fields, external reports, files, exports and search. Exercise real company setup, approvals, submitted and cancelled receipts and GL reconciliation. Verify mobile and desktop Arabic layouts, Excel and print output, notification settings, high-volume report timings and timeline performance. The tests do not certify these areas.
