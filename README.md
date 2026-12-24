# Custom PR · العلاقات العامة

The **pr-custom** repository extends the existing Frappe application **custom_pr**. Its separate Desk workspace is at `/app/custom-pr`. Use one checkout per bench. Installing a second copy under another Python name would register duplicate hooks and DocTypes.

## Getting started

1. Follow [Installation](docs/installation.md) or [Upgrade](docs/upgrade.md) on a staging site.
2. Assign **PR Director** to the PR lead. Configure **PR Settings → Donor Access By**. Choose Relationship Status or State.
3. Add one row per user and allowed value in **Donor State Access**. Assign **PR User** to regular staff. An empty mapping denies access.
4. Open Donors from the Custom PR workspace. Use **Donor 360** on a saved donor, or create an activity, interest or authorized Donation Entry.
5. Review [permissions](docs/permissions.md), [testing](docs/testing.md) and [migration](docs/migration.md) before any live rollout.

The app uses the shared Non Profit Donor and standard Project. Relief Management retains its existing workflow. Accounting Custom retains responsibility for approvals, exchange rates, journals and posting. See [architecture](docs/architecture.md), [reports](docs/reports.md) and [accounting integration](docs/accounting-integration.md).

Development build for Frappe 15. Production acceptance is outstanding. License GPL-3.0.
