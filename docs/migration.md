# Legacy migration

Back up the site and files. Restore them in staging. Inspect Donor metadata, scripts, print formats, saved reports and existing shares. Confirm the meaning of reference_name and custom_mandoub with the data owner. The patch retains legacy columns and hides reference. Repeated names and collisions with representatives go into the private review file. No financial history is imported. Preserve the first migration summary before rerunning the patch.

On a site with the PR fields already present, preview without writing donor links.

```sh
bench --site SITE execute custom_pr.patches.v1_0.migrate_donor_representatives.execute --kwargs '{"dry_run": 1}'
```

Inspect private/files/custom_pr_migration/preview.json. The installation hook and legacy patch perform actual mapping for unambiguous values and write donor_representatives.json. Compare counts and verify source values manually. Existing links are preserved.

The CLI-only custom_pr.migration.import_legacy_pr.import_files accepts UTF-8 tab-delimited files. Use templates/representatives.tsv and templates/donors.tsv. Provide identifier_path, individuals_path and optionally organizations_path. Specify individual_type and organization_type for localized master names. Dry run defaults to 1. Resolve every name collision and unknown identifier before a controlled import. Use stable legacy codes across files. Check for duplicate codes across both donor types before importing. Reconcile totals and repeat the preview after import.

Use native Data Import templates for PR Activity and PR Interest, including legacy_reference and project rows. Explicitly supply empty historical snapshots where unknown. Verify blank handling on a sample before bulk entry. Send legacy financial vouchers through the existing accounting migration and reconcile by currency, payment, project, journal and cancellation. Never recreate existing receipts.
