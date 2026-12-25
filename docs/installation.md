# Installation

Use Frappe 15 and ERPNext 15 with Non Profit, HRMS, Accounting Custom and Relief Management installed first. HRMS provides Salary Slip for the accounting migration. Local app dependencies are checked before installation because Frappe 15 attempts to resolve bare names in required_apps on GitHub.

In a separate development bench, fetch the repository under the technical name custom_pr. Replace SITE and REPOSITORY with the test site and approved Git URL.

```sh
bench get-app custom_pr REPOSITORY
bench --site SITE backup --with-files
bench --site SITE install-app custom_pr
bench --site SITE migrate
bench build --app custom_pr
bench --site SITE clear-cache
```

Installation creates role permissions, fields, workspace, reports and cards. It attempts unambiguous legacy representative mappings. Always rehearse on a restored copy and examine the private migration summary. Never run install-app again to update an existing installation.

## Recovering an interrupted install

If installation fails during after_install while creating the Donor Identifier field, the app may already be registered. Keep the existing backup. With the corrected develop branch checked out, run clear-cache, install-app custom_pr and migrate in that order. An already-installed message is expected when registration succeeded. Migration synchronizes the module before applying custom fields. Check that PR Representative exists and both Donor representative links open it. Build the app, clear Desk and website caches and restart the bench services. Do not uninstall the application to recover missing metadata.
