I've drafted one defect in `qe-artifacts/PAY-101/08-defects.json` with status `draft`. Nothing was created externally.

**[Checkout/Promo] SAVE10 discount rounds a half-cent down (2.005 -> 2.00) when the subtotal is 20.05**
- **Severity:** High, because the severity matrix lists "discount calculated wrongly" as a High example. Suggested priority is P2, but that's the PO's call. It's one cent, only on half-cent results; the PO could raise it a level because it's on the checkout path.
- **Build / run:** 787c767, run demo-1. This was the only failure out of 98 tests.
- **Steps:** call `apply_code(Decimal("20.05"), "SAVE10")` and read `discount`.
- **Expected:** `2.01`, from the project's "round half up to 2 decimals" rule in `CLAUDE.md:20` and from TC-002.
- **Actual:** `2.00`. Error: `AssertionError: Decimal('2.00') == Decimal('2.01') @ tests/test_promo.py:11`
- **Links:** PAY-101, TC-002, run demo-1.
- **Notes for developer (labelled as a hypothesis):** commit 787c767 switched `src/checkout/promo.py:19` to `ROUND_HALF_EVEN`. This discount also feeds the PAY-102 free-shipping amount in `src/checkout/totals.py:17`, so check those totals after the fix.

Things to know:
- **No duplicate check:** there's no tracker connected, so I couldn't search for an existing defect. The file says so in a `duplicate_check` field. Someone should search before filing it.
- **No AC IDs:** `qe-artifacts/PAY-101/` had no story, quality report or test-case files, so `ac_ids` is empty. The expected result cites the project rule and TC-002 instead.
- **Not validated:** I couldn't run commands in this session, so the skill's `validate.py` check didn't run. I compared the file to `defect.schema.json` by eye: all required fields are there and the enum values are valid. The extra fields (`duplicate_check`, `severity_rationale`, `notes_for_developer`) are allowed by the schema. Please run the validator once you have shell access:
  `python3 <repo>/qe-workflow/shared/scripts/validate.py defect qe-artifacts/PAY-101/08-defects.json`

Once you've reviewed it and someone has searched for duplicates, it can be filed in the tracker. Then record its `key` and set `status` to `created`.