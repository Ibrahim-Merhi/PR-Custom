# Custom PR

Production Public Relations and donor relationship management for Frappe/ERPNext 15.

Donor remains the sole relationship master. `PR Representative` is one shared master used for the distinct Identifier (معرّف) and Collector (مندوب) roles. PR Activity, PR Interest, and the existing Donation Entry store independent historical snapshots; changing Donor defaults never rewrites history.

The financial `Donation Entry.collector` remains linked to Collector Profile. PR history uses separate `pr_identifier` and `pr_collector` fields, preserving all Accounting Custom approval and GL logic. Donation reports keep currencies separate.

Install with `bench --site <site> install-app custom_pr`, then migrate and build. Dependencies are Frappe/ERPNext v15, Non Profit, Accounting Custom, HRMS Employee, and existing Branch/Project masters.

Roles are PR User, PR Officer, PR Manager, and PR Administrator. PR access grants no accounting rights. Arabic translations and native Frappe RTL support are included.

See [architecture](docs/architecture.md), [migration](docs/migration.md), [permissions](docs/permissions.md), and [testing](docs/testing.md).

License: GPL-3.0.
