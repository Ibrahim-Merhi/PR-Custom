# Accounting integration

Donation Entry remains the receipt. Its submitted payments provide donation_amount, currency, mode and cost center. The controller maintains legacy header mirrors. Adding those mirrors to the child values would count receipts twice. PR never posts a journal or applies a current exchange rate.

The installed accounting_custom.accounting.donation_gl.build_gl_entries uses doc.project for every payment. One project per receipt is supported. Multi-project GL allocation requires coordinated changes to Accounting Custom, including approval, journal synchronization, exact rounding and reversal tests. No PR-only allocation is posted or implied.
