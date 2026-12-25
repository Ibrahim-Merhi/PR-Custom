# Upgrade

Record the current app commits and create a restorable database and file backup. Restore to a separate site first. Review existing Donor permission level 8, explicit shares, legacy reference fields and competing report names before migrating. Stop if level 8 already covers unrelated sensitive fields. Confirm that shared users have the intended PR scope.

Update the existing custom_pr checkout to the reviewed revision. Run migrate, build and clear-cache as in installation.md. Set up the access rows before enabling regular staff. Compare Donor IDs, old fields and submitted accounting totals by currency against the backup. Recheck PR Donor Donation History and Accounting Custom’s Donor Donation History separately. For rollback restore the matched database, files and previous code together.

After the workspace rename, update bookmarks from /app/custom-pr to /app/pr. Verify the shared Donor field order if your site has a custom field_order property setter.
