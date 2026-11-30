**Verdict: VERIFIED**

All 15 automated TCs have a passing test. TC-016's regression check also passes. TC-017 and TC-018 are manual and I didn't run them.

| TC | AC | Result | Evidence |
|---|---|---|---|
| TC-001 | AC-1, AC-11 | passed | `test_TC_001_domestic_standard_60_is_free` |
| TC-002 | AC-1, AC-2, AC-4 | passed | `test_TC_002_threshold_boundary` |
| TC-003 | AC-3, AC-4 | passed | `test_TC_003_promo_drops_below_threshold` |
| TC-004 | AC-1, AC-2 | passed | `test_TC_004_promo_stays_at_or_above_threshold` |
| TC-005 | AC-4 | passed | `test_TC_005_nudge_message_text` |
| TC-006 | AC-4, AC-5 | passed | `test_TC_006_nudge_floor_and_below_band` |
| TC-007 | AC-6, AC-7, AC-11 | passed | `test_TC_007_method_region_matrix` |
| TC-008 | AC-7, AC-4 | passed | `test_TC_008_no_nudge_for_ineligible` |
| TC-009 | AC-8, AC-1, AC-4, AC-5 | passed | `test_TC_009_recalculation_is_stateless` |
| TC-010 | AC-9 | passed | `test_TC_010_shipping_not_counted` (shipping half only, as the plan says) |
| TC-011 | AC-10, AC-1 | passed | `test_TC_011_invalid_promo_uses_undiscounted_total` |
| TC-012 | AC-3, AC-1 | passed | `test_TC_012_promo_code_normalisation` |
| TC-013 | AC-11 | passed | `test_TC_013_result_contract` |
| TC-014 | AC-1, AC-2, AC-4 | passed | `test_TC_014_subcent_quantisation` |
| TC-015 | AC-1 | passed | `test_TC_015_unknown_rate_still_raises` |
| TC-016 | AC-6, AC-7, AC-11 | passed | The existing `test_cart.py`, `test_promo.py` and `test_shipping_totals.py` all pass. `git diff --exit-code main -- src/checkout/rates.py` exited 0 with no output. |
| TC-017 | AC-1, AC-4, AC-5, AC-8 | not run | Manual exploratory session for QE, blocked per the plan. |
| TC-018 | AC-1, AC-3, AC-10, AC-11 | not run | Manual exploratory session for QE. |

The tests are in `tests/test_totals_free_shipping.py`. Pytest collected 98 tests and all passed. I confirmed each TC has a test by name. I didn't list which parametrised rows ran.

**Plan mismatches:** none.
- The diff against `main` has four files: `src/checkout/free_shipping.py`, `src/checkout/totals.py`, `tests/test_free_shipping.py` and `tests/test_totals_free_shipping.py`. These are exactly the planned "Files that change".
- `rates.py`, `shipping.py`, `cart.py`, `promo.py` and the existing tests have no diff.
- The Deviations section is empty, and no deviations were needed.
- The working tree is clean (`git status --short` printed nothing).

**Commands run (each on its own):**
- `git diff --stat main`: exit 0
- `python3 -m pytest -q -v`: exit 0, 98 passed. This was an extra run I did for per-test output.
- `git diff --exit-code main -- src/checkout/rates.py`: exit 0
- `python3 -m pytest -q`: exit 0, 98 passed. This is the plan's Proof command, run exactly as written.
- `git status --short`: exit 0

CLAUDE.md says this demo has no build or lint step, so I ran none.