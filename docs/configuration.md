# Configuration

PR and Relief Management share **Donor → Details → State**. State is required when creating or saving a donor. Select the geographic State after Donor Type. Existing values stay in `custom_state`. Users editing this field need permission to select State records.

In PR Settings, add one Donor State Access row per user and geographic State. For example, add Tripoli and Beirut on separate rows for the same person. Match the State field on the donor, not the city or relationship status. Without a matching assignment, a regular user sees nothing. On upgrade, fill in or remove old rows with blank states before saving settings. Relationship status alone no longer grants access.

Verify the shared Donor Type records for Individual and Organization. Conditional fields and type cards use those exact names. Map localized legacy types before using those views. Grant the minimum necessary existing lookup access to Project, Employee, Branch and Contact. PR roles do not confer management access to those masters.
