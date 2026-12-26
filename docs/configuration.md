# Configuration

PR and Relief Management share **Donor → Details → State**. State is required when creating or saving a donor. Select the geographic State after Donor Type. Existing values stay in `custom_state`. Users editing this field need permission to select State records.

In PR Settings, add one Donor State Access row per user and geographic State. For example, add Tripoli and Beirut on separate rows for the same person. Match the State field on the donor, not the city or relationship status. Without a matching assignment, a regular user sees nothing. On upgrade, fill in or remove old rows with blank states before saving settings. Relationship status alone no longer grants access.

Verify the shared Donor Type records for Individual and Organization. Conditional fields and type cards use those exact names. Map localized legacy types before using those views. Grant the minimum necessary existing lookup access to Project, Employee, Branch and Contact. PR roles do not confer management access to those masters.

## Donor creation and accounts

The Desk Add Donor dialog uses the Arabic name as Donor Name and offers a locally generated English spelling. Review the spelling before saving. The six inputs are required in this dialog. State remains mandatory on the full form. The donor profile retains both spellings. The Accounts section uses the existing Mandoub field when available, otherwise it displays the PR collector as Mandoub.

Only Accounts Managers with donor write permission can add or remove account rows. This also applies to automated saves under other roles, including the separate Accounting collector shortcut that attempts to append an account. Use the shared Donor form and have an Accounts Manager configure accounts.
