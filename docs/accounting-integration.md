# Accounting integration

Donation Entry remains the receipt. Its submitted payments provide donation_amount, currency, mode and cost center. The controller maintains legacy header mirrors. Adding those mirrors to the child values would count receipts twice. PR never posts a journal or applies a current exchange rate.

The installed accounting_custom.accounting.donation_gl.build_gl_entries uses doc.project for every payment. One project per receipt is supported. Multi-project GL allocation requires coordinated changes to Accounting Custom, including approval, journal synchronization, exact rounding and reversal tests. No PR-only allocation is posted or implied.

## PR receipts

A PR Donation Entry records one payment. Its creator selects an assigned donor, company, branch, payment method and amount. The date, donor name, default company, matching donor branch and payment currency are filled where available. Configure payment accounts for the company before use. Saved intake records are immutable.

Accounts Manager and Finance Officer can find the PR Donation Entry list through search or the PR receipts button on Donation Entry. Open a receipt and choose Review in Accounting. Users with creation rights can prepare a linked Donation Entry. Check donor account, receiving account and cost center before saving. Each PR receipt can link to one accounting entry. Saving a PR receipt alone creates no journal and does not count towards posted donations.
