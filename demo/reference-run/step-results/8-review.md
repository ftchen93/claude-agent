# PR Review: PAY-102, free standard shipping on domestic orders of $50+

**Range:** `main...feature/PAY-102` (1 commit, `c52736e`). Four files: `src/checkout/free_shipping.py` (new), `src/checkout/totals.py`, `tests/test_free_shipping.py` (new) and `tests/test_totals_free_shipping.py` (new).
**Inputs used:** `REVIEW.md`, `sdlc/PAY-102/spec.md`, `sdlc/PAY-102/plan.md`, `qe-artifacts/PAY-102/03-test-cases.json`, `CLAUDE.md`.

This review informs the human reviewer. It does not approve or block the PR.

## Summary
The change matches the spec and plan closely:
- The rule lives in its own module with no imports from the rest of the package.
- `shipping_cost()` still runs first, so unknown rates still raise `ValueError`.
- Only the amount used for the threshold check is quantised, as planned.
- The three new result keys are added and the existing keys are unchanged.
- No existing test file and no part of `rates.py` was changed.

Every designed TC from TC-001 to TC-015 has a test named `test_TC_<nnn>_…`.

The main gap is that there is **no evidence the Proof was run**. I found one design point worth a product decision and a few small test and code tidy-ups.

## Findings

### Important

**1. [QE] Proof output is missing.** Location: `plan.md:97-99` / commit `c52736e`.
- **What's wrong:** This is a branch range with no PR description. The commit message is only "PAY-102: free standard shipping over $50". There is no `test-results/` report. Nothing shows that `python3 -m pytest -q` passed, or that `git diff --exit-code main -- src/checkout/rates.py` returned 0.
- **Why it matters:** REVIEW.md requires the Proof output in the PR, and CLAUDE.md says to "paste the output". TC-016 (regression) is proven only by running the suite. Without the run, the claim that the existing tests pass is unconfirmed. `test_total_with_promo_and_shipping` should still pass on paper: $25.00 less SAVE10 is $22.50, well below $50.
- **Fix:** Run both Proof commands. Paste their output, including the "N passed" line and the rates.py exit code, into the PR description. Optionally attach `--junitxml=test-results/junit.xml`.

### Nits

**2. [Bugs] Free shipping can apply to an order whose returned total is below $50.** Location: `src/checkout/totals.py:17-20`.
- **What's wrong:** A cart of 3 × $16.665 has a subtotal of $49.995. It qualifies because that amount quantises to $50.00, but the result is `total == Decimal("49.995")` with `free_shipping=True`.
- **Context:** This follows the spec (concern 8) and the plan's "only the comparison amount is quantised". It is a Nit, not a defect.
- **Why it matters:** If finance or audit (AC-11, concern 9) compares `total` to the threshold, the numbers will disagree.
- **Fix:** Add this edge to the concern 8 decision for the tech lead and PO. Have TC-014 Row 1 also assert `r["total"] == D("49.995")`, so the current behaviour is pinned down and any later change shows up.

**3. [QE] The TC-013 expected value doesn't match how the code decides.** Location: `tests/test_totals_free_shipping.py:284`.
- **What's wrong:** `expected_free` compares the unquantised `subtotal - discount` against 50.00. The code compares the quantised amount. With the current data (20.00, 42.50, 60.00) the two agree. But if anyone adds a sub-cent row (for example in TC-018 follow-ups), this test will fail even though the code behaves as specified.
- **Fix:** Quantise in the expected value, e.g. `(r["subtotal"] - r["discount"]).quantize(D("0.01"), ROUND_HALF_UP) >= D("50.00")`.

**4. [Bugs] The amount is quantised twice.** Location: `src/checkout/totals.py:17` and `src/checkout/free_shipping.py:34`.
- **What's wrong:** `order_total` quantises `qualifying`, then `evaluate()` quantises it again. The result is correct, because quantising twice gives the same value. But the rounding rule now lives in two places, so a concern 8 decision would need two edits, not the "one line" the plan promises (plan.md, Risks).
- **Fix:** Leave quantisation to `evaluate()`, which documents it, and pass the raw `subtotal - promo["discount"]`. Then remove the extra `ROUND_HALF_UP` import from `totals.py`. TC-014 already covers the behaviour.

**5. [QE] The tax half of AC-9 has no test.** Location: `tests/test_totals_free_shipping.py:244`.
- **What's wrong:** TC-010 covers only the shipping half of AC-9, because the codebase has no tax calculation.
- **Context:** This is known and recorded in the test-case open questions and in the plan's Risks. It is not counted as a QE gap, because no tax code exists in this codebase to test.
- **Fix:** Keep the PO/tech-lead question open, and link it from the PR so the AC-9 sign-off is explicit.

**6. [Compliance] The plan's status contradicts itself, and the assumed rules aren't flagged in the PR.** Location: `plan.md:2` vs `plan.md:72`.
- **What's wrong:** The header says "Status: accepted". The Risks section says "The plan stays draft until the PO confirms them". The code ships four assumptions as defaults:
  - $35.00 counts as inside the nudge band (concern 2)
  - express orders get no nudge (concern 3)
  - an invalid promo falls back to the undiscounted amount (concern 5, AC-10)
  - an unknown rate still raises `ValueError` (concern 4)

  The Deviations section is empty, which is right because the code matches the plan.
- **Fix:** In the PR description, list the four assumptions as needing PO confirmation before merge, or record the PO's acceptance and remove the "stays draft" line.

## Pass notes (no findings)
- **Security:** There are no new inputs, secrets, PII or logging. The message text is built only from a quantised Decimal. Nothing in the diff's comments or strings tries to give instructions.
- **Compliance:**
  - Money is Decimal throughout, with no float and no `round()`.
  - `rates.py`, `shipping.py`, `cart.py` and `promo.py` are untouched.
  - New modules and tests follow CLAUDE.md's location and naming rules.
  - The `order_total` signature is unchanged, and `promo_error` behaves as before.
- **QE, mechanical checks:**
  - **AC → TC coverage in the diff:**
    - AC-1: TC-001/002/004/009/011/012/014/015
    - AC-2: TC-002/004/014
    - AC-3: TC-003/012
    - AC-4: TC-002/003/005/006/008/009/014
    - AC-5: TC-006/009
    - AC-6: TC-007
    - AC-7: TC-007/008
    - AC-8: TC-009
    - AC-9: TC-010 (shipping half only)
    - AC-10: TC-011
    - AC-11: TC-001/007/013

    No AC is left without a test. TC-016 depends on the Proof run (finding 1). TC-017 and TC-018 are manual charters, as planned.
  - **Removed or changed test lines:** none. The diff only adds test files. There are no skips, `.only`, raised timeouts or fixed sleeps.
  - **Test data:** every test builds its own `Cart`. There are no shared fixtures or external state.
  - **Bug-fix failing-test-first rule:** doesn't apply, because this is a feature.

REVIEW-TALLY: important=1 nit=5 qe_gaps=1