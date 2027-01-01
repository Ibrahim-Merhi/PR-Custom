# Configuration

PR and Relief Management share **Donor → Details → State**. State is required when creating or saving a donor. Select the geographic State after Donor Type. Existing values stay in `custom_state`. Users editing this field need permission to select State records.

In PR Settings, add one Donor State Access row per user and geographic State. For example, add Tripoli and Beirut on separate rows for the same person. Match the State field on the donor, not the city or relationship status. Without a matching assignment, a regular user sees nothing. On upgrade, fill in or remove old rows with blank states before saving settings. Relationship status alone no longer grants access.

Verify the shared Donor Type records for Individual and Organization. Conditional fields and type cards use those exact names. Map localized legacy types before using those views. Grant the minimum necessary existing lookup access to Project, Employee, Branch and Contact. PR roles do not confer management access to those masters.

## Donor creation and accounts

The Desk Add Donor dialog uses the Arabic name as Donor Name and offers a locally generated English spelling. Review the spelling before saving. The six inputs are required in this dialog. State remains mandatory on the full form. Details displays both spellings. The Accounts section uses the existing Mandoub field when available, otherwise it displays the PR collector as Mandoub.

Only Accounts Managers with donor write permission can add or remove account rows. This also applies to automated saves under other roles, including the separate Accounting collector shortcut that attempts to append an account. Use the shared Donor form and have an Accounts Manager configure accounts.

## Anonymous donations in PR and Relief Management

1. In PR → Representatives, a PR Director, PR Administrator or System Manager maintains one active record per Mandoub or reference. Enter the name, State and Phone Number. Both selectors use this directory.
2. In PR Settings → Create shared donor, select Company, State, Donation Type and the Default Account approved by Finance. Repeat once for each combination in use. This action requires Accounts Manager, write access to PR Settings and permission to create Donors. It creates one shared accounting party per combination. Each gift reuses that party regardless of the alias or Mandoub.
3. Give intake staff PR User, allow Custom PR and assign states in PR Settings. Relief Management staff also need access to their workspace. A regular PR User with no assigned states cannot record an anonymous donation.
4. Open Donation Entry in either workspace. Select فاعل خير or فاعلة خير, choose Mandoub and confirm State. Reference Name is optional and fills Reference Phone. Enter Alias Name only when requested. Show Alias on Receipt defaults to off. Enable it to print a name such as فاعل خير (ن.ح). Check Receipt Name, enter payment details and save.
5. Finance uses Review in Accounting to complete project allocation and the existing approval process. Use PR Donor Donation History to filter posted donations by Mandoub, Reference Name, State and Project. Count receipts or amounts to measure anonymous giving. Shared donors cannot give a count of distinct people.

The upgrade leaves historical donations and journals in place. Review legacy donor names containing فاعل خير separately before deciding how to classify them. A shared Mandoub or alias alone does not establish identity. Test each custom receipt template with alias printing both off and on before rollout.
