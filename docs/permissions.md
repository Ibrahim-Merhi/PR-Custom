# Access controls

| Role | Access |
| --- | --- |
| PR Director | All PR states and clearance levels, representatives, settings, reports, shared Donor management and PR Notes |
| PR User | Read donors assigned through PR Settings, create and edit permitted activities and interests, open operational reports |
| System Manager | Administrative bypass |
| Existing PR Officer, Manager and Administrator | Retained for compatibility. Their prior rights remain. Manager and Administrator can see sensitive activities. |

Regular PR users see Donors and Donation Entry in the PR workspace. State assignments limit donors, activities and interests. Only their own PR Donation Entry records for currently assigned states are visible. The shared accounting Donation Entry list and forms are blocked for regular PR users. Accounts Manager, Finance Officer, System Manager and PR management roles take priority if combined with PR User. These roles bypass the PR state filter. Existing accounting permissions still apply.

PR Notes uses level 8 for Directors and System Managers. Review all site-specific Custom DocPerm overrides before adopting that level. For Public and Internal records, normal role checks still apply. Confidential and Restricted require management clearance. New PR Activity and Interest attachments must be private.

Frappe 15 can combine explicit document shares with permission conditions using OR. The app blocks new public shares and direct shares to scoped users on the five controlled DocTypes. Audit and resolve existing shares before assigning roles, including users changing from Director to PR User. Custom SQL, external APIs, prepared reports, cached exports and existing public files outside this app need independent review.

No PR role grants Donation Entry, journal, ledger or other financial rights. Existing accounting read and report permissions are required for financial summaries.
