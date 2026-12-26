# Upgrade

Record the current app commits and create a restorable database and file backup. Restore to a separate site first. Review existing Donor permission level 8, explicit shares, legacy reference fields and competing report names before migrating. Stop if level 8 already covers unrelated sensitive fields. Confirm that shared users have the intended PR scope.

Update the existing custom_pr checkout to the reviewed revision. Run migrate, build and clear-cache as in installation.md. Set up the access rows before enabling regular staff. Compare Donor IDs, old fields and submitted accounting totals by currency against the backup. Recheck PR Donor Donation History and Accounting Custom’s Donor Donation History separately. For rollback restore the matched database, files and previous code together.

After the workspace rename, update bookmarks from /app/custom-pr to /app/pr. Verify the shared Donor field order if your site has a custom field_order property setter.

## Donor IDs

Back up the database and files and schedule downtime before this migration. Test against a recent copy of the live database to estimate runtime. The first upgrade renames legacy donors oldest first using Frappe's native document rename. It reserves existing DNR numbers, preserves nonempty Arabic names, fills missing Arabic names from the old donor name, and retains the previous key in custom_pr_previous_id. It leaves missing states unassigned. New IDs use four or more digits. The original name remains available as donor_name for accounting and relief reports.

For large migrations the patch checkpoints between donors before Frappe reaches its write limit. If interrupted, keep the site offline and rerun migrate after resolving the error. Completed numbers are retained. Compare counts, linked donation totals, sponsor links, addresses and PR activities with the backup before reopening. External integrations, bookmarks and plain text references may require the old-to-new mapping. You can retrieve it as Administrator in the site console with the following query.

```python
frappe.get_all("Donor", fields=["custom_pr_previous_id", "name"], filters={"custom_pr_previous_id": ["is", "set"]})
```
