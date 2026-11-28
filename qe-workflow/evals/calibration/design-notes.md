# Design notes (read only after scoring)

What each invented story was built to exercise. These are the author's intentions, **not**
expected scores: your scores are the reference. If you disagree with an intention, your
score wins.

| Story | Domain | Built to test |
|---|---|---|
| CAL-01 | Banking | Strong story across every criterion, including NFR and design link |
| CAL-02 | Healthcare | No acceptance criteria, vague value, epic-sized scope (should hard fail) |
| CAL-03 | Logistics | Decent start, but "good quality" is untestable; no failure paths (no camera, upload fails); privacy of photos not mentioned |
| CAL-04 | HR | Strong rules and edge cases (part-time, parental leave, idempotency); no UI, so `ux_reference` N/A |
| CAL-05 | SaaS | Only vague adjectives; no numbers (should hard fail on testability) |
| CAL-06 | Insurance | Strong, but depends on a service still in procurement (dependency risk) |
| CAL-07 | Education | Happy path only; file format, permissions and data rules missing |
| CAL-08 | Retail | Strong, with a quantified peak-load NFR |
| CAL-09 | Platform | A technical task disguised as a story: no user, no value, no AC |
| CAL-10 | Government | Strong, with accessibility and assisted-digital NFRs |
| CAL-11 | SaaS | Broad AC with "It should be secure"; no attribute mapping, de-provisioning or failure cases |
| CAL-12 | Payments | Strong: approvals, limits and audit |
| CAL-13 | Healthcare | Reasonable AC, but no time zones, missed-dose rules, privacy or dependencies |
| CAL-14 | Finance | An epic: huge scope and a clear goal, but no AC |
| CAL-15 | Logistics | Strong, with timing rules, spike handling and an offline case |
| CAL-16 | Retail | Bullet AC without specifics: moderation rules, limits and verification missing |
| CAL-17 | SaaS / API | Strong backend story; no UI, so `ux_reference` N/A |
| CAL-18 | HR | Good AC, but no dependencies (calendar, ATS) or data retention |
| CAL-19 | Banking | Solution-first ("using AI"); "high accuracy" not quantified |
| CAL-20 | Education | Strong, with rounding and timing edge cases and sensitive-data rules |
| CAL-21 | Insurance | Design link only; no AC, success measure or scope boundaries |
| CAL-22 | Finance | Good fuzzy-match rules, but no NFR and few dependencies; mostly backend |
| CAL-23 | SaaS | Good, compact UI story with a contrast NFR; no stated value |
| CAL-24 | Logistics | Contradictory AC (AC-3 blocks saving, AC-4 allows it); rules by reference only |
| CAL-25 | Healthcare | Strong, privacy-heavy, with audit and 2FA |

The rough spread is 10 strong, 8 middling and 7 weak, so both pass and fail decisions are
well represented.
