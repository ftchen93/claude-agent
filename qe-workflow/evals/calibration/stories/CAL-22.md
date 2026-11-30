# PAY-905 Detect duplicate supplier invoices

As an accounts payable clerk, I want the system to flag likely duplicate supplier invoices before they are paid so that we don't pay the same invoice twice.

## Acceptance criteria
- AC-1: Given a new invoice with the same supplier, invoice number and amount as an existing invoice in the last 12 months, then it is marked "Duplicate - blocked" and can't be approved for payment.
- AC-2: Given the same supplier and amount, an invoice date within 7 days, and an invoice number that differs only by punctuation, spaces or leading zeros, then it is marked "Possible duplicate" and needs a second approver.
- AC-3: Given a clerk overrides a "Possible duplicate" flag, then a reason is required and recorded.
- AC-4: Credit notes are excluded from duplicate checks.

## Scope
In: invoices entered or imported into the AP module. Out: expense claims.

## Dependencies
Invoice import from OCR service.
