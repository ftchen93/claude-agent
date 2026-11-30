I wrote 18 test cases for PAY-102 to `qe-artifacts/PAY-102/03-test-cases.json`, and the file passes `validate.py test-cases`. All 11 acceptance criteria (AC-1 to AC-11) have at least one test case. Nothing was pushed to an external tool.

I used `sdlc/PAY-102/spec.md` as the source and kept its AC IDs. There is no `02-dor-result.json` for this story, so there were no Definition of Ready blockers to carry over. Expected shipping amounts are taken from the real rates in `rates.py` ($4.99, $9.99, $14.99, $29.99) and the promo codes in `promo.py`. Money is compared as exact `Decimal` values, never floats. Cases that differ only in data are merged into one case with a data table.

| ID | Title | Covers | Type | Pri |
|---|---|---|---|---|
| TC-001 | $60 domestic standard order gets free shipping | AC-1, AC-11 | functional | P1 |
| TC-002 | Threshold boundary at $49.99 / $50.00 / $50.01 | AC-1, AC-2, AC-4 | boundary | P1 |
| TC-003 | Promo code takes a $50+ cart below $50: normal rate charged | AC-3, AC-4 | functional | P1 |
| TC-004 | Promo code leaves the cart at $50 or more (including exactly $50.00): still free | AC-1, AC-2 | functional | P1 |
| TC-005 | "Add $X.XX for free shipping" message text and amount | AC-4 | functional | P1 |
| TC-006 | Nudge floor at $34.99 / $35.00 / $35.01, plus empty cart and $20 | AC-4, AC-5 | boundary | P2 |
| TC-007 | Method × region matrix at $60: only standard domestic is free | AC-6, AC-7, AC-11 | functional | P1 |
| TC-008 | No nudge for international or express orders in the $35–$50 band | AC-7, AC-4 | negative | P2 |
| TC-009 | Recalculating after adding and removing items | AC-8, AC-1, AC-4, AC-5 | functional | P1 |
| TC-010 | Shipping doesn't count towards the $50 | AC-9 | negative | P1 |
| TC-011 | Invalid or expired promo code: undiscounted total qualifies and the promo error is still returned | AC-10, AC-1 | negative | P1 |
| TC-012 | Lowercase and padded promo codes are still applied | AC-3, AC-1 | functional | P2 |
| TC-013 | New result fields, `Decimal` types and total arithmetic for every combination | AC-11 | integration | P1 |
| TC-014 | Item totals with fractions of a cent ($49.995) are rounded before comparing | AC-1, AC-2, AC-4 | boundary | P2 |
| TC-015 | Unknown shipping method or region still raises `ValueError` | AC-1 | negative | P3 |
| TC-016 | Existing tests pass unchanged and `rates.py` is untouched | AC-6, AC-7, AC-11 | integration | P1 |
| TC-017 | Exploratory session: how the order summary shows the messages (manual, UI) | AC-1, AC-4, AC-5, AC-8 | exploratory_charter | P2 |
| TC-018 | Exploratory session: rounding and promo edge cases near $50 | AC-1, AC-3, AC-10, AC-11 | exploratory_charter | P3 |

Every case except TC-017 can run as a unit test against `order_total()`. TC-017 is a manual UI session, because this repo has no UI.

**Open questions**
- **Tax (AC-9):** the codebase has no tax calculation, so only the "shipping doesn't count" part of AC-9 is tested. The tax part needs an owner.
- **Expected results that rest on spec assumptions:** these cases follow the spec's current assumptions and need re-checking once the product owner decides:
  - TC-006: is $35.00 inside the nudge band? (concern 2)
  - TC-008: do express orders get the nudge? (concern 3)
  - TC-011: should an invalid promo fall back to the undiscounted total? (AC-10, concern 5)
  - TC-014: should $49.995 round up and qualify? (concern 8)
  - TC-015: what happens when the rate lookup fails? (concern 4)
- **Not designed yet:**
  - UI placement, live update and accessibility (concerns 10 and 11): TC-017 is an exploratory session until these are specified.
  - Returns (concern 7).
  - Configurable thresholds or offer dates (concern 6).
  - Audit logging (concern 9).

Someone should review these cases before they go into a test management tool. After that, the implementation plan should cite these TC IDs as its Proof, including all 10 P1 scripted cases.