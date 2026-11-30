# Plan: Free standard shipping on domestic orders of $50 or more (from spec.md 2026-11-28)
ID: PAY-102 · Engineer: unassigned · Status: accepted (by engineer, SIMULATED for demo, 2026-11-28) 

Inputs: `sdlc/PAY-102/spec.md` (accepted 2026-11-28, SIMULATED for demo),
`qe-artifacts/PAY-102/03-test-cases.json` (TC-001 to TC-018, generated 2026-11-28).

## Files that change
- `src/checkout/free_shipping.py` (new): pure rule module. Holds
  `FREE_SHIPPING_THRESHOLD = Decimal("50.00")`, `NUDGE_FLOOR = Decimal("35.00")`, the message
  text, and `evaluate(qualifying_amount: Decimal, method: str, region: str) -> dict` returning
  `{"free": bool, "message": str | None}`. No imports from the rest of the package, so it can be
  unit-tested alone and swapped for config later (concern 6).
- `src/checkout/totals.py` (changed): `order_total` keeps its signature. It computes the
  qualifying amount (`subtotal - promo["discount"]`, quantised to 0.01 `ROUND_HALF_UP`), still
  calls `shipping_cost(method, region)` first (so unknown method or region still raises
  `ValueError`), calls `free_shipping.evaluate()`, charges `Decimal("0.00")` when free, and adds
  the keys `shipping_rate`, `free_shipping` and `shipping_message`. Existing keys and the
  `promo_error` behaviour are unchanged.
- `tests/test_free_shipping.py` (new): direct unit tests of `evaluate()` (threshold, nudge band,
  message format, method and region eligibility). Mirrors the new module, as CLAUDE.md asks.
- `tests/test_totals_free_shipping.py` (new): the designed test cases at the `order_total()`
  level, one test per TC, named `test_TC_<nnn>_<what>`, data-table rows via
  `pytest.mark.parametrize`. Carts are built in-test with `Cart.add`, no shared fixtures.
- Not changed: `src/checkout/rates.py` (generated, protected), `shipping.py`, `cart.py`,
  `promo.py`, and the existing tests `tests/test_shipping_totals.py`, `tests/test_promo.py`,
  `tests/test_cart.py` (TC-016 relies on them running unmodified).

## Order of work
1. Add `src/checkout/free_shipping.py` with the constants and `evaluate()`, and
   `tests/test_free_shipping.py` covering: free at ≥ 50.00 (inclusive), nudge
   `f"Add ${FREE_SHIPPING_THRESHOLD - amount} for free shipping"` with the difference quantised
   to 0.01 `ROUND_HALF_UP` for 35.00 ≤ amount < 50.00, `None` below 35.00, and `None`/not free
   for any method other than `standard` or region other than `domestic`. No float, no `round()`.
   Rule-level groundwork for TC-002, TC-005, TC-006, TC-007, TC-008.
2. Wire `evaluate()` into `order_total` in `src/checkout/totals.py`: qualifying amount from
   the subtotal minus the discount actually applied (zero on promo error), quantised before
   comparison; `shipping_rate` from `shipping_cost()`; charged `shipping` is `0.00` when free,
   else the rate; `total = subtotal - discount + shipping`. Add
   `tests/test_totals_free_shipping.py` with the core behaviour, which proves TC-001, TC-002,
   TC-004, TC-005, TC-006, TC-007, TC-008.
3. Promo interaction tests (no further code expected, the qualifying amount already uses the
   applied discount), which proves TC-003, TC-011, TC-012.
4. Threshold edge cases: shipping excluded from the threshold, sub-cent quantisation,
   stateless recalculation, which proves TC-009, TC-010, TC-014.
5. Contract and error-path tests: full result-key and Decimal-type contract over the
   method × region × subtotal × code matrix, and `ValueError` for unknown method or region on a
   qualifying cart, which proves TC-013, TC-015.
6. Regression: run the full suite with the existing test files untouched and confirm
   `rates.py` has no diff against `main`, which proves TC-016.
7. Hand TC-017 and TC-018 to QE as exploratory sessions (see Proof).

## Risks
- **Existing callers or tests that assume `shipping == shipping_cost()`.** Any domestic
  standard order of $50+ now charges $0.00. Today's only totals test
  (`test_total_with_promo_and_shipping`, $25.00 with SAVE10) stays below the threshold, so it
  should pass unchanged. If any existing test fails, it's reported (TC-016), not edited.
  Riskiest step: step 2, because it changes the meaning of `shipping` for every caller. Mitigated
  by keeping the carrier rate visible as `shipping_rate` and by the TC-013 contract test.
- **Rounding at the threshold (concern 8).** `cart.subtotal()` isn't quantised, so $49.995
  must be quantised before comparison (it qualifies under ROUND_HALF_UP). Only the comparison
  amount is quantised. The returned `subtotal` and `total` keep today's unquantised behaviour,
  so this change doesn't alter totals for sub-cent carts that don't qualify. TC-014 and TC-018
  watch this. If concern 8 is decided differently, only the quantise line and TC-014 Row 1
  change.
- **Nudge amount formatting.** A `Decimal` subtraction like `50.00 - 42.5` gives `7.50` only if
  both operands carry 2 places. The plan quantises the difference explicitly, and TC-005 and
  TC-013 assert the exact string and the `^Add \$\d+\.\d{2} for free shipping$` format.
- **Assumed rules that may change:** $35.00 inclusive (concern 2, TC-006 Row 4), no express
  nudge (concern 3, TC-008 Row 4), undiscounted threshold on an invalid or expired promo
  (concern 5, AC-10 / TC-011), `ValueError` kept on unknown rate (concern 4, TC-015). Each sits
  in one constant or branch in `free_shipping.py` or `totals.py`, so a decision changes one line
  plus its TC rows. The plan stays draft until the PO confirms them or accepts them as assumed.
- **Order of `shipping_cost()` and the rule.** If the rule ran first, a qualifying order with an
  unknown method or region could return $0.00 instead of raising. Keeping `shipping_cost()` first
  preserves today's error (TC-015).
- **Tax half of AC-9 isn't testable here.** The codebase has no tax calculation. TC-010 covers
  the shipping half only; the tax half stays an open question for the PO and tech lead.
- **Not covered by this change:** returns and claw-back (concern 7), UI placement and
  accessibility (concerns 10, 11), audit logging beyond the result fields (concern 9),
  configurable or time-boxed thresholds (concern 6).

## Alternatives considered
- **Put the rule inline in `totals.py`.** Fewer files, but mixes the promotional rule with
  totals arithmetic and makes the threshold harder to test or later move to config. Rejected;
  the spec names a separate `free_shipping.py`.
- **Return a zero rate from `shipping_cost()` or change `rates.py`.** Rejected: `rates.py` is
  generated and protected, and `shipping_cost()` must keep reporting the true carrier rate for
  `shipping_rate` (AC-11).
- **Quantise `cart.subtotal()` itself.** Would also fix sub-cent totals, but changes `cart.py`
  behaviour for every caller and is outside this story. Rejected; only the comparison amount is
  quantised.
- **Feature flag or configurable thresholds now.** Undecided (concern 6). Module constants keep
  the change small; a flag can wrap `evaluate()` later without touching `totals.py`.
- **Add tests to `tests/test_shipping_totals.py`.** Rejected so that TC-016 can show the
  existing file passes unmodified.

## Proof
- Command: `python3 -m pytest -q`
- Regression check for rates.py (TC-016), run on its own: `git diff --exit-code main -- src/checkout/rates.py` (exit 0, no output)
- TC-001 (AC-1, AC-11): `tests/test_totals_free_shipping.py::test_TC_001_domestic_standard_60_is_free` (new)
- TC-002 (AC-1, AC-2, AC-4): `tests/test_totals_free_shipping.py::test_TC_002_threshold_boundary` (new, parametrised 49.99 / 50.00 / 50.01)
- TC-003 (AC-3, AC-4): `tests/test_totals_free_shipping.py::test_TC_003_promo_drops_below_threshold` (new, parametrised)
- TC-004 (AC-1, AC-2): `tests/test_totals_free_shipping.py::test_TC_004_promo_stays_at_or_above_threshold` (new, parametrised)
- TC-005 (AC-4): `tests/test_totals_free_shipping.py::test_TC_005_nudge_message_text` (new, parametrised)
- TC-006 (AC-4, AC-5): `tests/test_totals_free_shipping.py::test_TC_006_nudge_floor_and_below_band` (new, parametrised; Row 4 assumes $35.00 inclusive, concern 2)
- TC-007 (AC-6, AC-7, AC-11): `tests/test_totals_free_shipping.py::test_TC_007_method_region_matrix` (new, parametrised)
- TC-008 (AC-7, AC-4): `tests/test_totals_free_shipping.py::test_TC_008_no_nudge_for_ineligible` (new, parametrised; Row 4 assumes no express nudge, concern 3)
- TC-009 (AC-8, AC-1, AC-4, AC-5): `tests/test_totals_free_shipping.py::test_TC_009_recalculation_is_stateless` (new)
- TC-010 (AC-9): `tests/test_totals_free_shipping.py::test_TC_010_shipping_not_counted` (new, parametrised; shipping half of AC-9 only, no tax in codebase)
- TC-011 (AC-10, AC-1): `tests/test_totals_free_shipping.py::test_TC_011_invalid_promo_uses_undiscounted_total` (new, parametrised; follows proposed AC-10, concern 5)
- TC-012 (AC-3, AC-1): `tests/test_totals_free_shipping.py::test_TC_012_promo_code_normalisation` (new, parametrised)
- TC-013 (AC-11): `tests/test_totals_free_shipping.py::test_TC_013_result_contract` (new, parametrised over subtotal × method/region × code)
- TC-014 (AC-1, AC-2, AC-4): `tests/test_totals_free_shipping.py::test_TC_014_subcent_quantisation` (new, parametrised; Row 1 pending concern 8)
- TC-015 (AC-1): `tests/test_totals_free_shipping.py::test_TC_015_unknown_rate_still_raises` (new, parametrised; current behaviour pending concern 4)
- TC-016 (AC-6, AC-7, AC-11): existing `tests/test_shipping_totals.py`, `tests/test_promo.py`, `tests/test_cart.py` run unmodified by the command above, plus the `rates.py` diff check above
- Rule-level support (not a separate TC): `tests/test_free_shipping.py` unit-tests `free_shipping.evaluate()` for the same boundaries as TC-002, TC-005, TC-006, TC-007, TC-008
- Manual / exploratory: TC-017 (AC-1, AC-4, AC-5, AC-8), order summary rendering charter, run by QE against a storefront that consumes `order_total()`; blocked until the UX mockup and accessibility requirement exist (concerns 10, 11). TC-018 (AC-1, AC-3, AC-10, AC-11), 45-minute money and promo edge charter, run by QE locally after step 5; findings go to session notes or defects.

## Deviations
<!-- Filled in during implementation. When the work departs from the plan, record it here
     in the same commit. -->
