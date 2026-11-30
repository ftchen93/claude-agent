# INS-509 Upload documents for a home insurance claim

As a policyholder making a home insurance claim, I want to upload photos and receipts online so that my claim can be assessed without posting paperwork.

## Acceptance criteria
- AC-1: Given an open claim, when I upload a JPG, PNG, HEIC or PDF file up to 20 MB, then it appears in the claim's document list with name, size and upload time.
- AC-2: Given a file over 20 MB or another type, when I upload it, then it is rejected with "Files must be JPG, PNG, HEIC or PDF and under 20 MB".
- AC-3: Up to 30 files per claim; the 31st is rejected with "You can upload up to 30 files".
- AC-4: Given a closed claim, then the upload button is hidden.
- AC-5: Every uploaded file is virus-scanned before an assessor can open it; infected files are quarantined and the customer sees "One file couldn't be accepted. Please upload a different copy."

## Business rules
- Documents are retained for 7 years after the claim closes.
- Assessors are notified when new documents arrive on a claim assigned to them.

## Scope
In: web portal. Out: mobile app (next quarter), motor claims.

## Dependencies
Document store (S3-compatible, existing), malware scanning service (new, procurement in progress).
