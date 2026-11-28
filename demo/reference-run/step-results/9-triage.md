Run demo-1 (build 787c767) has one failure out of 98 tests. I classified it as a product bug with high confidence. The triage file passed `validate.py triage`.

Triage file: `<workdir>/qe-artifacts/runs/demo-1/06-triage-demo-1.json`

**Counts by category:** product_bug 1, test_bug 0, environment 0, flaky 0, test_data 0.

| Signature | Tests affected | Category | Confidence | Route |
|---|---|---|---|---|
| `AssertionError: Decimal('2.00') == Decimal('2.01')` at `tests/test_promo.py:11` | 1 (`test_TC_002_rounds_half_up`) | product_bug | high | defect-raising |

**Evidence:**
- **Failure:** `apply_code(20.05, "SAVE10")` returns a discount of 2.00. The test expects 2.01, because 2.005 should round half up.
- **Cause:** commit 787c767 ("tidy promo rounding") changed `src/checkout/promo.py` from `ROUND_HALF_UP` to `ROUND_HALF_EVEN`. Half-even rounds 2.005 down to 2.00.
- **Other tests:** the other 97 tests pass, so there is no sign of an outage or a broader breakage.
- **Not checked:** no retry or run-history data was available. I didn't assess flakiness, but the failure is deterministic and traces to a specific commit.

**Self-heal:** no failures are eligible. This is a product bug, and the test's expectation is correct.

I haven't raised a defect. Do you want me to hand this to `defect-raising`?