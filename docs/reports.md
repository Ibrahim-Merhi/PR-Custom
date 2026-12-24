# Reports

Thirty script reports use custom_pr/reporting.py. The workspace groups five donor views, seven receipt reports, eight activity reports, five interest reports, one representative performance view and four follow-up reports. PR Donor Donation History has a distinct name from Accounting Custom’s report.

The stale donor cutoff defaults to 90 days. Without Donations means without submitted payments visible to the accounting user. Monthly totals count distinct documents per currency. Do not sum counts across currencies or roles. Project estimates use one row per interest project. Representative performance keeps Identifier and Collector metrics separate. Cancellation excludes receipts from all totals. Drill down through source links in detail views. Native report export requires the applicable role permissions.

Test reporting on a representative staging volume. Several reports load the permitted parent set before applying secondary filters and grouping. Avoid broad date ranges until measured.
